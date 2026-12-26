//! What every Rust exercise can use (`use gym::*;`): the node types. The module `bridge` is the Rust side of the
//! bridge: it reads calls from a pipe, runs them and answers on a second pipe (their file descriptors are the two
//! arguments of the program). The code that names the learner's functions is generated (gymlib/bridge/codegen.py); gymlib/bridge/wire.py is the other side of every
//! encoding here.

use std::cell::RefCell;
use std::rc::Rc;

/// A node of a singly linked list that owns the rest of the list, as on LeetCode.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ListNode {
    pub val: i32,
    pub next: Option<Box<ListNode>>,
}

impl ListNode {
    pub fn new(val: i32) -> Self {
        ListNode { val, next: None }
    }
}

/// A node of a binary tree. Shared (`Rc`) and changeable (`RefCell`), as on LeetCode.
#[derive(Debug, PartialEq, Eq)]
pub struct TreeNode {
    pub val: i32,
    pub left: Option<Rc<RefCell<TreeNode>>>,
    pub right: Option<Rc<RefCell<TreeNode>>>,
}

impl TreeNode {
    pub fn new(val: i32) -> Self {
        TreeNode { val, left: None, right: None }
    }
}

/// A list node that several places may point to, so that a list can contain a cycle (a `Box` cannot).
#[derive(Debug)]
pub struct SharedNode {
    pub val: i32,
    pub next: Option<Rc<RefCell<SharedNode>>>,
}

/// A node of a graph.
#[derive(Debug)]
pub struct GraphNode {
    pub val: i32,
    pub neighbors: Vec<Rc<RefCell<GraphNode>>>,
}

impl GraphNode {
    pub fn new(val: i32) -> Self {
        GraphNode { val, neighbors: vec![] }
    }
}

pub mod bridge {
    use super::*;
    use std::any::Any;
    use std::cell::Cell;
    use std::collections::{BTreeMap, BTreeSet, HashMap, HashSet, VecDeque};
    use std::fs::File;
    use std::hash::Hash;
    use std::io::{Read, Write};
    use std::mem::ManuallyDrop;
    use std::os::fd::FromRawFd;
    use std::time::{Duration, Instant};

    pub struct Reader<'a> {
        b: &'a [u8],
        pub nodes: Nodes,
    }
    #[derive(Default)]
    pub struct Writer {
        pub b: Vec<u8>,
        pub nodes: Nodes,
    }

    /// The nodes that came with a call (`given`) and those of its answer (`rows`: number, value, links).
    #[derive(Default)]
    pub struct Nodes {
        lists: HashMap<i32, Box<ListNode>>, // the head of every chain -> the chain
        trees: Vec<Rc<RefCell<TreeNode>>>,
        shared: Vec<Rc<RefCell<SharedNode>>>,
        graph: Vec<Rc<RefCell<GraphNode>>>,
        ids: HashMap<usize, i32>, // address -> number in the call
        rows: Vec<Vec<u8>>,
        place: HashMap<usize, i32>, // address -> row of the answer
        todo: Vec<Box<dyn FnOnce(&mut Nodes)>>,
    }

    impl<'a> Reader<'a> {
        fn take(&mut self, n: usize) -> &'a [u8] {
            let (a, b) = self.b.split_at(n);
            self.b = b;
            a
        }
        pub fn u8(&mut self) -> u8 { self.take(1)[0] }
        pub fn u16(&mut self) -> u16 { u16::from_ne_bytes(self.take(2).try_into().unwrap()) }
        pub fn u32(&mut self) -> usize { u32::from_ne_bytes(self.take(4).try_into().unwrap()) as usize }
        pub fn i32(&mut self) -> i32 { i32::from_ne_bytes(self.take(4).try_into().unwrap()) }
    }
    impl Writer {
        pub fn len(&mut self, n: usize) { self.b.extend((n as u32).to_ne_bytes()) }
        pub fn i32(&mut self, v: i32) { self.b.extend(v.to_ne_bytes()) }
    }

    pub trait Codec: Sized {
        fn read(r: &mut Reader) -> Self;
        fn write(&self, w: &mut Writer);
        fn read_many(r: &mut Reader, n: usize) -> Vec<Self> { (0..n).map(|_| Self::read(r)).collect() }
    }

    macro_rules! number {
        ($($t:ty as $wire:ty),*) => {$(impl Codec for $t {
            fn read(r: &mut Reader) -> Self { <$wire>::from_ne_bytes(r.take(size_of::<$wire>()).try_into().unwrap()) as $t }
            fn write(&self, w: &mut Writer) { w.b.extend((*self as $wire).to_ne_bytes()) }
            fn read_many(r: &mut Reader, n: usize) -> Vec<Self> {
                r.take(n * size_of::<$wire>()).chunks_exact(size_of::<$wire>()).map(|c| <$wire>::from_ne_bytes(c.try_into().unwrap()) as $t).collect()
            }
        })*};
    }
    number!(i8 as i64, u8 as i64, i16 as i64, u16 as i64, i32 as i32, u32 as u32, i64 as i64, u64 as u64, isize as i64, usize as u64, f64 as f64, f32 as f64);

    impl Codec for bool {
        fn read(r: &mut Reader) -> Self { r.u8() != 0 }
        fn write(&self, w: &mut Writer) { w.b.push(*self as u8) }
    }
    impl Codec for char {
        fn read(r: &mut Reader) -> Self { char::from_u32(r.u32() as u32).unwrap() }
        fn write(&self, w: &mut Writer) { w.len(*self as usize) }
    }
    impl Codec for String {
        fn read(r: &mut Reader) -> Self {
            let n = r.u32();
            String::from_utf8(r.take(n).to_vec()).unwrap()
        }
        fn write(&self, w: &mut Writer) { w.len(self.len()); w.b.extend(self.as_bytes()) }
    }
    impl<T: Codec> Codec for Vec<T> {
        fn read(r: &mut Reader) -> Self { let n = r.u32(); T::read_many(r, n) }
        fn write(&self, w: &mut Writer) { w.len(self.len()); self.iter().for_each(|x| x.write(w)) }
    }
    macro_rules! collection {
        ($($t:ident [$($bound:tt)*]),*) => {$(impl<T: Codec + $($bound)*> Codec for $t<T> {
            fn read(r: &mut Reader) -> Self { let n = r.u32(); (0..n).map(|_| T::read(r)).collect() }
            fn write(&self, w: &mut Writer) { w.len(self.len()); self.iter().for_each(|x| x.write(w)) }
        })*};
    }
    collection!(VecDeque [Sized], HashSet [Eq + Hash], BTreeSet [Ord]);
    macro_rules! mapping {
        ($($t:ident [$($bound:tt)*]),*) => {$(impl<K: Codec + $($bound)*, V: Codec> Codec for $t<K, V> {
            fn read(r: &mut Reader) -> Self { let n = r.u32(); (0..n).map(|_| { let k = K::read(r); (k, V::read(r)) }).collect() }
            fn write(&self, w: &mut Writer) { w.len(self.len()); self.iter().for_each(|(k, v)| { k.write(w); v.write(w) }) }
        })*};
    }
    mapping!(HashMap [Eq + Hash], BTreeMap [Ord]);
    impl<T: Codec> Codec for Option<T> {
        fn read(r: &mut Reader) -> Self { if bool::read(r) { Some(T::read(r)) } else { None } }
        fn write(&self, w: &mut Writer) { self.is_some().write(w); if let Some(x) = self { x.write(w) } }
    }
    impl<T: Codec, const N: usize> Codec for [T; N] {
        fn read(r: &mut Reader) -> Self { Vec::<T>::read(r).try_into().ok().expect("bridge: wrong length") }
        fn write(&self, w: &mut Writer) { w.len(N); self.iter().for_each(|x| x.write(w)) }
    }
    macro_rules! tuple {
        ($($n:ident $i:tt),*) => {impl<$($n: Codec),*> Codec for ($($n,)*) {
            fn read(r: &mut Reader) -> Self { ($($n::read(r),)*) }
            fn write(&self, w: &mut Writer) { $(self.$i.write(w);)* }
        }};
    }
    tuple!(A 0, B 1);
    tuple!(A 0, B 1, C 2);
    tuple!(A 0, B 1, C 2, D 3);

    // ------------------------------------------------------------ nodes
    impl Nodes {
        /// The answer names nodes by their numbers in the call.
        pub fn numbers_for(&mut self, w: &mut Writer) { w.nodes.ids = std::mem::take(&mut self.ids) }
        pub fn read_lists(r: &mut Reader) {
            let n = r.u32();
            let raw: Vec<(i32, i32)> = (0..n).map(|_| (r.i32(), r.i32())).collect();
            let mut inner = vec![false; n];
            for &(_, next) in raw.iter().filter(|x| x.1 >= 0) {
                assert!(!inner[next as usize], "bridge: two nodes share a tail, which Option<Box<ListNode>> cannot express");
                inner[next as usize] = true;
            }
            for head in (0..n).filter(|&i| !inner[i]) {
                let mut chain = vec![];
                let mut i = head as i32;
                while i >= 0 {
                    chain.push(i);
                    i = raw[i as usize].1;
                }
                let mut rest: Option<Box<ListNode>> = None;
                for &i in chain.iter().rev() {
                    let node = Box::new(ListNode { val: raw[i as usize].0, next: rest.take() });
                    r.nodes.ids.insert(&*node as *const ListNode as usize, i);
                    rest = Some(node);
                }
                r.nodes.lists.insert(head as i32, rest.unwrap());
            }
        }
        pub fn read_trees(r: &mut Reader) {
            let n = r.u32();
            let raw: Vec<(i32, i32, i32)> = (0..n).map(|_| (r.i32(), r.i32(), r.i32())).collect();
            let all: Vec<_> = raw.iter().map(|x| Rc::new(RefCell::new(TreeNode::new(x.0)))).collect();
            let at = |i: i32| if i < 0 { None } else { Some(all[i as usize].clone()) };
            for (i, x) in raw.iter().enumerate() {
                let mut node = all[i].borrow_mut();
                (node.left, node.right) = (at(x.1), at(x.2));
            }
            r.nodes.ids = all.iter().enumerate().map(|(i, x)| (Rc::as_ptr(x) as usize, i as i32)).collect();
            r.nodes.trees = all;
        }
        pub fn read_shared(r: &mut Reader) {
            let n = r.u32();
            let raw: Vec<(i32, i32)> = (0..n).map(|_| (r.i32(), r.i32())).collect();
            let all: Vec<_> = raw.iter().map(|x| Rc::new(RefCell::new(SharedNode { val: x.0, next: None }))).collect();
            for (i, x) in raw.iter().enumerate().filter(|(_, x)| x.1 >= 0) {
                all[i].borrow_mut().next = Some(all[x.1 as usize].clone());
            }
            r.nodes.ids = all.iter().enumerate().map(|(i, x)| (Rc::as_ptr(x) as usize, i as i32)).collect();
            r.nodes.shared = all;
        }
        pub fn read_graph(r: &mut Reader) {
            let n = r.u32();
            let raw: Vec<(i32, Vec<i32>)> = (0..n).map(|_| { let v = r.i32(); let k = r.u32(); (v, (0..k).map(|_| r.i32()).collect()) }).collect();
            let all: Vec<_> = raw.iter().map(|x| Rc::new(RefCell::new(GraphNode::new(x.0)))).collect();
            for (i, x) in raw.iter().enumerate() {
                all[i].borrow_mut().neighbors = x.1.iter().map(|&j| all[j as usize].clone()).collect();
            }
            r.nodes.ids = all.iter().enumerate().map(|(i, x)| (Rc::as_ptr(x) as usize, i as i32)).collect();
            r.nodes.graph = all;
        }
        /// The row of a node in the answer; the first time a node is met, `visit` fills the row in later.
        fn add(&mut self, address: usize, visit: impl FnOnce(&mut Nodes, usize) + 'static) -> i32 {
            if let Some(&row) = self.place.get(&address) {
                return row;
            }
            let row = self.rows.len();
            self.place.insert(address, row as i32);
            self.rows.push(vec![]);
            self.todo.push(Box::new(move |nodes| visit(nodes, row)));
            row as i32
        }
        fn fill(&mut self, row: usize, address: usize, val: i32, links: &[i32]) {
            let id = self.ids.get(&address).copied().unwrap_or(-1);
            self.rows[row] = [id, val].iter().chain(links).flat_map(|x| x.to_ne_bytes()).collect();
        }
        /// Writes the table of the answer's nodes behind the values that refer to it.
        pub fn finish(w: &mut Writer) {
            while let Some(visit) = w.nodes.todo.pop() {
                visit(&mut w.nodes);
            }
            w.i32(w.nodes.rows.len() as i32);
            let rows = std::mem::take(&mut w.nodes.rows);
            rows.iter().for_each(|row| w.b.extend(row));
        }
    }
    impl Codec for Box<ListNode> {
        fn read(r: &mut Reader) -> Self {
            let i = r.i32();
            r.nodes.lists.remove(&i).expect("bridge: only the first node of a list can be passed")
        }
        fn write(&self, w: &mut Writer) {
            let first = w.nodes.rows.len() as i32;
            w.i32(first);
            let mut at = Some(self);
            while let Some(node) = at {
                let row = w.nodes.rows.len();
                w.nodes.rows.push(vec![]);
                let next = if node.next.is_some() { row as i32 + 1 } else { -1 };
                w.nodes.fill(row, &**node as *const ListNode as usize, node.val, &[next]);
                at = node.next.as_ref();
            }
        }
    }
    impl Codec for Rc<RefCell<TreeNode>> {
        fn read(r: &mut Reader) -> Self { let i = r.i32(); r.nodes.trees[i as usize].clone() }
        fn write(&self, w: &mut Writer) {
            fn add(n: &mut Nodes, x: &Option<Rc<RefCell<TreeNode>>>) -> i32 {
                let Some(x) = x.clone() else { return -1 };
                n.add(Rc::as_ptr(&x) as usize, move |n, row| {
                    let node = x.borrow();
                    let links = [add(n, &node.left), add(n, &node.right)];
                    n.fill(row, Rc::as_ptr(&x) as usize, node.val, &links)
                })
            }
            let row = add(&mut w.nodes, &Some(self.clone()));
            w.i32(row)
        }
    }
    impl Codec for Rc<RefCell<SharedNode>> {
        fn read(r: &mut Reader) -> Self { let i = r.i32(); r.nodes.shared[i as usize].clone() }
        fn write(&self, w: &mut Writer) {
            fn add(n: &mut Nodes, x: &Option<Rc<RefCell<SharedNode>>>) -> i32 {
                let Some(x) = x.clone() else { return -1 };
                n.add(Rc::as_ptr(&x) as usize, move |n, row| {
                    let link = add(n, &x.borrow().next);
                    n.fill(row, Rc::as_ptr(&x) as usize, x.borrow().val, &[link])
                })
            }
            let row = add(&mut w.nodes, &Some(self.clone()));
            w.i32(row)
        }
    }
    impl Codec for Rc<RefCell<GraphNode>> {
        fn read(r: &mut Reader) -> Self { let i = r.i32(); r.nodes.graph[i as usize].clone() }
        fn write(&self, w: &mut Writer) {
            fn add(n: &mut Nodes, x: Rc<RefCell<GraphNode>>) -> i32 {
                n.add(Rc::as_ptr(&x) as usize, move |n, row| {
                    let node = x.borrow();
                    let mut links = vec![node.neighbors.len() as i32];
                    links.extend(node.neighbors.iter().map(|nb| add(n, nb.clone())).collect::<Vec<_>>());
                    n.fill(row, Rc::as_ptr(&x) as usize, node.val, &links)
                })
            }
            let row = add(&mut w.nodes, self.clone());
            w.i32(row)
        }
    }

    // ------------------------------------------------------------ functions of the test
    macro_rules! callback {
        ($kind:ident $($a:ident $n:ident),*) => {impl<$($a: Codec + 'static,)* R: Codec + 'static> Codec for Box<dyn $kind($($a),*) -> R> {
            fn read(r: &mut Reader) -> Self {
                let id = r.i32();
                Box::new(move |$($n: $a),*| {
                    let before = Instant::now();
                    let mut w = Writer::default();
                    w.i32(id);
                    $($n.write(&mut w);)*
                    send(2, &w.b);
                    let Some(answer) = receive() else { std::process::exit(0) };
                    WAITED.set(WAITED.get() + before.elapsed());
                    R::read(&mut Reader { b: &answer, nodes: Nodes::default() })
                })
            }
            fn write(&self, _: &mut Writer) { unreachable!() }
        }};
    }
    callback!(Fn);
    callback!(FnMut);
    callback!(Fn A a);
    callback!(FnMut A a);
    callback!(Fn A a, B b);
    callback!(FnMut A a, B b);

    // ------------------------------------------------------------ arguments and time
    thread_local! {
        static SPENT: Cell<Duration> = const { Cell::new(Duration::ZERO) };
        static WAITED: Cell<Duration> = const { Cell::new(Duration::ZERO) };
        static KEPT: RefCell<Option<(usize, Box<dyn Any>)>> = const { RefCell::new(None) };
    }
    pub fn timed<T>(f: impl FnOnce() -> T) -> T {
        WAITED.set(Duration::ZERO);
        let start = Instant::now();
        let out = f();
        SPENT.set(SPENT.get() + start.elapsed().saturating_sub(WAITED.get()));
        out
    }
    /// A long list of numbers that is passed again and again travels once: the Python side then only names it.
    pub fn numbers<T: Codec + Clone + 'static>(r: &mut Reader) -> Vec<T> {
        let kind = r.u8();
        if kind == 0 {
            return Codec::read(r);
        }
        let id = r.u32();
        KEPT.with_borrow_mut(|kept| {
            if kind == 1 {
                *kept = Some((id, Box::new(<Vec<T>>::read(r))));
            }
            let (have, list) = kept.as_ref().expect("bridge: unknown stored list");
            assert!(*have == id, "bridge: unknown stored list");
            list.downcast_ref::<Vec<T>>().unwrap().clone()
        })
    }

    // ------------------------------------------------------------ the loop
    fn pipe(n: usize) -> ManuallyDrop<File> {
        static FDS: std::sync::OnceLock<Vec<i32>> = std::sync::OnceLock::new();
        let fds = FDS.get_or_init(|| std::env::args().skip(1).filter_map(|x| x.parse().ok()).collect());
        if fds.len() != 2 {
            eprintln!("This program is started by the gym.");
            std::process::exit(2)
        }
        ManuallyDrop::new(unsafe { File::from_raw_fd(fds[n]) })
    }
    const CALLS: usize = 0;
    const ANSWERS: usize = 1;
    fn receive() -> Option<Vec<u8>> {
        let mut n = [0u8; 4];
        pipe(CALLS).read_exact(&mut n).ok()?;
        let mut buf = vec![0u8; u32::from_ne_bytes(n) as usize];
        pipe(CALLS).read_exact(&mut buf).ok()?;
        Some(buf)
    }
    fn send(status: u8, body: &[u8]) {
        let _ = std::io::stdout().flush();
        let mut out = ((body.len() + 1) as u32).to_ne_bytes().to_vec();
        out.push(status);
        out.extend(body);
        if pipe(ANSWERS).write_all(&out).is_err() {
            std::process::exit(1)
        }
    }
    pub fn serve(dispatch: impl FnMut(u16, &mut Reader, &mut Writer)) {
        let mut dispatch = dispatch;
        thread_local!(static PANIC: RefCell<String> = const { RefCell::new(String::new()) });
        std::panic::set_hook(Box::new(|info| {
            let text = info.payload_as_str().unwrap_or("panic").to_string();
            let line = info.location().map(|l| format!("\x1f{}:{}", l.file(), l.line())).unwrap_or_default();
            PANIC.set(text + &line);
        }));
        while let Some(buf) = receive() {
            SPENT.set(Duration::ZERO);
            let result = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
                let mut r = Reader { b: &buf, nodes: Nodes::default() };
                let mut w = Writer::default();
                let fn_ = r.u16();
                dispatch(fn_, &mut r, &mut w);
                w.b.extend((SPENT.get().as_nanos() as i64).to_ne_bytes());
                w.b
            }));
            match result {
                Ok(body) => send(0, &body),
                Err(_) => {
                    let text = PANIC.take();
                    let status = if text.starts_with("not yet implemented") { 3 } else { 1 };
                    send(status, text.as_bytes())
                }
            }
        }
    }
    /// Recursion as deep as a list of 10^5 nodes must fit: run on a thread with a large stack.
    pub fn run(f: impl FnOnce() + Send + 'static) {
        std::thread::Builder::new().stack_size(512 << 20).spawn(f).unwrap().join().ok();
    }
}
