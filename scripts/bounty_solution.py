#!/usr/bin/env python3
"""
Solution for: [bounty] Python port — find the shadiest fixed-length walk along a street
Problem: Given a list of shade values and a window size k, find the maximum sum of a contiguous subarray of length k.
"""

def find_shadiest_walk(shade_values: list[int], k: int) -> int:
    """
    Finds the maximum shade sum for a fixed-length walk of size k.
    Uses a sliding window approach for O(n) efficiency.
    """
    n = len(shade_values)
    if k <= 0 or k > n:
        return 0
    
    # Calculate sum of first window
    current_shade = sum(shade_values[:k])
    max_shade = current_shade
    
    # Slide the window
    for i in range(k, n):
        current_shade = current_shade - shade_values[i - k] + shade_values[i]
        if current_shade > max_shade:
            max_shade = current_shade
            
    return max_shade

if __name__ == "__main__":
    # Example usage:
    # Street shade values: [1, 5, 2, 8, 3, 1], Walk length: 3
    # Windows: [1,5,2]=8, [5,2,8]=15, [2,8,3]=13, [8,3,1]=12
    # Result: 15
    import sys
    try:
        data = [1, 5, 2, 8, 3, 1]
        k = 3
        print(f"Max shade: {find_shadiest_walk(data, k)}")
    except Exception as e:
        print(f"Error: {e}")
