// The C++ side of the bridge: reads calls from a pipe, runs them, answers on a second pipe (their file descriptors
// are the two arguments of the program).
// The code that names the learner's functions is generated (gymlib/bridge/codegen.py). Values travel in the
// machine's byte order; gymlib/bridge/wire.py is the other side of every encoding here.
#pragma once

#include "gym.hpp"

#include <chrono>
#include <cxxabi.h>
#include <pthread.h>
#include <sys/resource.h>
#include <typeinfo>
#include <unistd.h>

namespace bridge {

struct Reader {
    const char* p = nullptr;
    template <class T> T raw() { T v; memcpy(&v, p, sizeof v); p += sizeof v; return v; }
};
struct Writer {
    string b;
    template <class T> void raw(T v) { b.append(reinterpret_cast<const char*>(&v), sizeof v); }
};

// ---------------------------------------------------------------- the clock: only the learner's code is timed
inline int64_t spent = 0;
struct Clock {
    chrono::steady_clock::time_point start = chrono::steady_clock::now();
    ~Clock() { spent += chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now() - start).count(); }
};

// ---------------------------------------------------------------- pipes
inline int calls = 0, answers = 1;
inline bool read_all(char* p, size_t n) {
    while (n) { auto k = read(calls, p, n); if (k <= 0) return false; p += k; n -= k; }
    return true;
}
inline void send(char status, const string& body) {
    cout.flush();
    uint32_t len = body.size() + 1;
    string out(reinterpret_cast<char*>(&len), 4);
    out += status; out += body;
    const char* p = out.data();
    for (size_t n = out.size(); n;) { auto k = write(answers, p, n); if (k <= 0) _exit(1); p += k; n -= k; }
}
inline bool receive(string& buf) {
    uint32_t n;
    if (!read_all(reinterpret_cast<char*>(&n), 4)) return false;
    buf.resize(n);
    return read_all(buf.data(), n);
}

// ---------------------------------------------------------------- nodes: a table of them travels before the values
template <class N> struct Shape;
template <> struct Shape<ListNode> {
    static void read(Reader& r, ListNode* x, vector<ListNode*>& all) { x->next = at(r, all); }
    static ListNode* at(Reader& r, vector<ListNode*>& all) { int i = r.raw<int32_t>(); return i < 0 ? nullptr : all[i]; }
    template <class F> static void write(Writer& w, ListNode* x, F&& add) { w.raw<int32_t>(add(x->next)); }
};
template <> struct Shape<TreeNode> {
    static void read(Reader& r, TreeNode* x, vector<TreeNode*>& all) {
        int a = r.raw<int32_t>(), b = r.raw<int32_t>();
        x->left = a < 0 ? nullptr : all[a]; x->right = b < 0 ? nullptr : all[b];
    }
    template <class F> static void write(Writer& w, TreeNode* x, F&& add) { int a = add(x->left), b = add(x->right); w.raw<int32_t>(a); w.raw<int32_t>(b); }
};
template <> struct Shape<GraphNode> {
    static void read(Reader& r, GraphNode* x, vector<GraphNode*>& all) {
        for (int k = r.raw<int32_t>(); k > 0; --k) x->neighbors.push_back(all[r.raw<int32_t>()]);
    }
    template <class F> static void write(Writer& w, GraphNode* x, F&& add) {
        w.raw<int32_t>(x->neighbors.size());
        for (auto* nb : x->neighbors) w.raw<int32_t>(add(nb));
    }
};

template <class N> struct Table {
    inline static vector<N*> given;           // the nodes that came with the call
    inline static unordered_map<N*, int> id;  // ... and their numbers
    inline static vector<N*> found;           // the nodes of the answer
    inline static unordered_map<N*, int> place;
    static void read(Reader& r) {
        given.clear(); id.clear(); found.clear(); place.clear();
        int n = r.raw<int32_t>();
        for (int i = 0; i < n; ++i) { given.push_back(new N()); id[given[i]] = i; }
        for (auto* x : given) { x->val = r.raw<int32_t>(); Shape<N>::read(r, x, given); }
    }
    static int add(N* x) {
        if (!x) return -1;
        auto [it, fresh] = place.try_emplace(x, int(found.size()));
        if (fresh) found.push_back(x);
        return it->second;
    }
    static void write(Writer& w) {
        Writer rows;
        for (size_t i = 0; i < found.size(); ++i) {
            auto it = id.find(found[i]);
            rows.raw<int32_t>(it == id.end() ? -1 : it->second);
            rows.raw<int32_t>(found[i]->val);
            Shape<N>::write(rows, found[i], add);
        }
        w.raw<int32_t>(found.size());
        w.b += rows.b;
    }
};

// ---------------------------------------------------------------- values
template <class T> struct Codec;
template <class T> T get(Reader& r) { return Codec<T>::read(r); }
template <class T> void put(Writer& w, const T& v) { Codec<T>::write(w, v); }

template <class T> concept Number = is_integral_v<T> && !is_same_v<T, bool> && !is_same_v<T, char>;
template <class T> using Wire = conditional_t<sizeof(T) == 4 || sizeof(T) == 8, T, int64_t>;

template <Number T> struct Codec<T> {
    static T read(Reader& r) { return static_cast<T>(r.raw<Wire<T>>()); }
    static void write(Writer& w, T v) { w.raw<Wire<T>>(v); }
};
template <> struct Codec<bool> {
    static bool read(Reader& r) { return r.raw<uint8_t>() != 0; }
    static void write(Writer& w, bool v) { w.raw<uint8_t>(v); }
};
template <> struct Codec<char> {
    static char read(Reader& r) { return r.raw<char>(); }
    static void write(Writer& w, char v) { w.raw<char>(v); }
};
template <floating_point T> struct Codec<T> {
    static T read(Reader& r) { return static_cast<T>(r.raw<double>()); }
    static void write(Writer& w, T v) { w.raw<double>(v); }
};
template <> struct Codec<string> {
    static string read(Reader& r) { auto n = r.raw<uint32_t>(); string s(r.p, n); r.p += n; return s; }
    static void write(Writer& w, const string& s) { w.raw<uint32_t>(s.size()); w.b += s; }
};
template <class S> struct Sequence {
    using T = typename S::value_type;
    static S read(Reader& r) {
        auto n = r.raw<uint32_t>();
        S s;
        for (uint32_t i = 0; i < n; ++i) s.insert(s.end(), get<T>(r));
        return s;
    }
    static void write(Writer& w, const S& s) { w.raw<uint32_t>(s.size()); for (const T& x : s) put<T>(w, x); }
};
template <class T> struct Codec<vector<T>> : Sequence<vector<T>> {};
template <class T> requires(Number<T> && (sizeof(T) == 4 || sizeof(T) == 8)) struct Codec<vector<T>> {
    static vector<T> read(Reader& r) {
        auto n = r.raw<uint32_t>();
        vector<T> v(n);
        if (n) memcpy(v.data(), r.p, n * sizeof(T));
        r.p += n * sizeof(T);
        return v;
    }
    static void write(Writer& w, const vector<T>& v) { w.raw<uint32_t>(v.size()); w.b.append(reinterpret_cast<const char*>(v.data()), v.size() * sizeof(T)); }
};
template <class T> struct Codec<deque<T>> : Sequence<deque<T>> {};
template <class T> struct Codec<list<T>> : Sequence<list<T>> {};
template <class T> struct Codec<set<T>> : Sequence<set<T>> {};
template <class T> struct Codec<unordered_set<T>> : Sequence<unordered_set<T>> {};
template <class M> struct Mapping {
    using K = typename M::key_type; using V = typename M::mapped_type;
    static M read(Reader& r) {
        auto n = r.raw<uint32_t>();
        M m;
        for (uint32_t i = 0; i < n; ++i) { K k = get<K>(r); m.emplace(std::move(k), get<V>(r)); }
        return m;
    }
    static void write(Writer& w, const M& m) { w.raw<uint32_t>(m.size()); for (const auto& [k, v] : m) { put<K>(w, k); put<V>(w, v); } }
};
template <class K, class V> struct Codec<map<K, V>> : Mapping<map<K, V>> {};
template <class K, class V> struct Codec<unordered_map<K, V>> : Mapping<unordered_map<K, V>> {};
template <class T> struct Codec<optional<T>> {
    static optional<T> read(Reader& r) { if (!get<bool>(r)) return nullopt; return get<T>(r); }
    static void write(Writer& w, const optional<T>& v) { put<bool>(w, v.has_value()); if (v) put<T>(w, *v); }
};
template <class A, class B> struct Codec<pair<A, B>> {
    static pair<A, B> read(Reader& r) { A a = get<A>(r); B b = get<B>(r); return {std::move(a), std::move(b)}; }
    static void write(Writer& w, const pair<A, B>& v) { put<A>(w, v.first); put<B>(w, v.second); }
};
template <class... Ts> struct Codec<tuple<Ts...>> {
    static tuple<Ts...> read(Reader& r) { return tuple<Ts...>{get<Ts>(r)...}; }  // braces: read from left to right
    static void write(Writer& w, const tuple<Ts...>& v) { apply([&](const Ts&... x) { (put<Ts>(w, x), ...); }, v); }
};
template <class N> requires requires { Shape<N>{}; } struct Codec<N*> {
    static N* read(Reader& r) { return get<bool>(r) ? Table<N>::given[r.raw<int32_t>()] : nullptr; }
    static void write(Writer& w, N* const& x) { put<bool>(w, x != nullptr); if (x) w.raw<int32_t>(Table<N>::add(x)); }
};
// A function of the test (a counter, a random number generator): calling it asks the Python side.
template <class R, class... A> struct Codec<function<R(A...)>> {
    static function<R(A...)> read(Reader& r) {
        int id = r.raw<int32_t>();
        return [id](A... a) -> R {
            auto before = chrono::steady_clock::now();
            Writer w;
            w.raw<int32_t>(id);
            (put<remove_cvref_t<A>>(w, a), ...);
            send(2, w.b);
            string buf;
            if (!receive(buf)) _exit(0);
            spent -= chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now() - before).count();
            Reader answer{buf.data()};
            return get<R>(answer);
        };
    }
};

// A long list of numbers that is passed again and again travels once: the Python side then only names it.
template <class T> T argument(Reader& r) {
    if constexpr (requires { requires Number<typename T::value_type> && sizeof(typename T::value_type) >= 4; requires is_same_v<T, vector<typename T::value_type>>; }) {
        static uint32_t kept_id = 0;
        static T kept;
        auto kind = r.raw<uint8_t>();
        if (kind == 0) return get<T>(r);
        auto id = r.raw<uint32_t>();
        if (kind == 1) { kept = get<T>(r); kept_id = id; }
        else if (id != kept_id) throw logic_error("bridge: unknown stored list");
        return kept;
    } else return get<T>(r);
}

template <class C> inline vector<C*> objects;

// ---------------------------------------------------------------- the loop
void dispatch(int fn, Reader& r, Writer& w);  // generated

inline string type_name(const exception& e) {
    int status = 0;
    unique_ptr<char, void (*)(void*)> s(abi::__cxa_demangle(typeid(e).name(), nullptr, nullptr, &status), free);
    string name = status == 0 ? s.get() : "exception";
    for (string junk : {"std::__1::", "std::"}) if (name.rfind(junk, 0) == 0) name = name.substr(junk.size());
    return name;
}

inline void* serve(void*) {
    string buf;
    while (receive(buf)) {
        Reader r{buf.data()};
        Writer w;
        int fn = r.raw<uint16_t>();
        spent = 0;
        try {
            dispatch(fn, r, w);
            w.raw<int64_t>(spent);
            send(0, w.b);
        } catch (const NotImplemented&) { send(3, "");
        } catch (const out_of_range& e) { send(4, e.what());
        } catch (const invalid_argument& e) { send(5, e.what());
        } catch (const exception& e) { send(1, type_name(e) + ": " + e.what());
        } catch (...) { send(1, "something that is not a std::exception was thrown"); }
    }
    return nullptr;
}

}  // namespace bridge

int main(int argc, char** argv) {
    if (argc != 3) { cerr << "This program is started by the gym.\n"; return 2; }
    bridge::calls = atoi(argv[1]);
    bridge::answers = atoi(argv[2]);
    // Recursion as deep as a list of 10^5 nodes must fit: run on a thread with a large stack.
    pthread_attr_t attr;
    pthread_attr_init(&attr);
    pthread_attr_setstacksize(&attr, size_t(512) << 20);
    pthread_t t;
    if (pthread_create(&t, &attr, bridge::serve, nullptr) != 0) { bridge::serve(nullptr); return 0; }
    pthread_join(t, nullptr);
    _exit(0);
}
