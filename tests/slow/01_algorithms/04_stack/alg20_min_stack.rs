// alg20 · Min Stack
pub struct MinStack {
    items: Vec<i32>,
}

impl MinStack {
    pub fn new() -> Self {
        MinStack { items: vec![] }
    }
    pub fn push(&mut self, x: i32) {
        self.items.push(x)
    }
    pub fn pop(&mut self) -> i32 {
        self.items.pop().unwrap()
    }
    pub fn top(&self) -> i32 {
        *self.items.last().unwrap()
    }
    pub fn get_min(&self) -> i32 {
        *self.items.iter().min().unwrap()
    }
}
