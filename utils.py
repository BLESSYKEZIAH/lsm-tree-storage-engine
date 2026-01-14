def levenshtein_distance(s1, s2):
    """
    DP Algorithm to calculate edit distance between two strings.
    Time Complexity: O(m*n)
    """
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)

    # The DP Table (using 2 rows to save space, or full matrix)
    previous_row = range(len(s2) + 1)
    
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]

def find_closest_key(target, key_list):
    """Finds the closest matching key using DP."""
    best_match = None
    min_dist = float('inf')
    
    for key in key_list:
        dist = levenshtein_distance(target, key)
        if dist < min_dist:
            min_dist = dist
            best_match = key
            
    return best_match if min_dist <= 2 else None