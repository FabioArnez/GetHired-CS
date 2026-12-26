// alg26 · First and Last Position of a Target
pub fn search_range(nums: &[i32], target: i32) -> Vec<i32> {
    let (mut first, mut last) = (-1, -1);
    for (i, &x) in nums.iter().enumerate() {
        if x == target {
            if first < 0 {
                first = i as i32;
            }
            last = i as i32;
        }
    }
    vec![first, last]
}
