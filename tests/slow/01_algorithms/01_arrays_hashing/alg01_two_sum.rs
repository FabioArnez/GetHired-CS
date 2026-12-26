// alg01 · Two Sum
pub fn two_sum(nums: &[i64], target: i64) -> Vec<usize> {
    for i in 0..nums.len() {
        for j in i + 1..nums.len() {
            if nums[i] + nums[j] == target {
                return vec![i, j];
            }
        }
    }
    vec![]
}
