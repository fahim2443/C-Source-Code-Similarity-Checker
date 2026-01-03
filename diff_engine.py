"""
Diff Algorithm Module
Implements the Myers diff algorithm for finding differences between two texts.
Used for highlighting similar and different parts of code.
"""

from typing import List, Tuple, NamedTuple
from enum import Enum


class DiffType(Enum):
    """Types of diff operations."""
    EQUAL = "equal"
    INSERT = "insert"
    DELETE = "delete"
    REPLACE = "replace"


class DiffLine(NamedTuple):
    """Represents a line in the diff result."""
    line_num1: int  # Line number in first file (0 if not present)
    line_num2: int  # Line number in second file (0 if not present)
    content1: str   # Content from first file
    content2: str   # Content from second file
    diff_type: DiffType


class DiffEngine:
    """
    Implements diff algorithms for comparing source code files.
    """
    
    @staticmethod
    def compute_lcs_length(lines1: List[str], lines2: List[str]) -> List[List[int]]:
        """
        Compute the Longest Common Subsequence length table.
        Used for finding common lines between two files.
        """
        m, n = len(lines1), len(lines2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if lines1[i - 1].strip() == lines2[j - 1].strip():
                    dp[i][j] = dp[i - 1][j - 1] + 1
                else:
                    dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
        
        return dp
    
    @staticmethod
    def backtrack_lcs(dp: List[List[int]], lines1: List[str], lines2: List[str]) -> List[Tuple[int, int]]:
        """
        Backtrack through LCS table to find matching line pairs.
        Returns list of (line1_index, line2_index) pairs.
        """
        matches = []
        i, j = len(lines1), len(lines2)
        
        while i > 0 and j > 0:
            if lines1[i - 1].strip() == lines2[j - 1].strip():
                matches.append((i - 1, j - 1))
                i -= 1
                j -= 1
            elif dp[i - 1][j] > dp[i][j - 1]:
                i -= 1
            else:
                j -= 1
        
        return list(reversed(matches))
    
    def compute_diff(self, text1: str, text2: str) -> List[DiffLine]:
        """
        Compute the diff between two texts.
        Returns a list of DiffLine objects representing the differences.
        """
        lines1 = text1.splitlines() if text1 else []
        lines2 = text2.splitlines() if text2 else []
        
        if not lines1 and not lines2:
            return []
        
        # Compute LCS
        dp = self.compute_lcs_length(lines1, lines2)
        matches = self.backtrack_lcs(dp, lines1, lines2)
        
        result = []
        idx1, idx2 = 0, 0
        match_idx = 0
        
        while idx1 < len(lines1) or idx2 < len(lines2):
            if match_idx < len(matches):
                match1, match2 = matches[match_idx]
                
                # Process lines before the next match
                while idx1 < match1 or idx2 < match2:
                    if idx1 < match1 and idx2 < match2:
                        # Both sides have unmatched lines - could be replacements
                        result.append(DiffLine(
                            line_num1=idx1 + 1,
                            line_num2=idx2 + 1,
                            content1=lines1[idx1],
                            content2=lines2[idx2],
                            diff_type=DiffType.REPLACE
                        ))
                        idx1 += 1
                        idx2 += 1
                    elif idx1 < match1:
                        # Only left side has unmatched line - deletion
                        result.append(DiffLine(
                            line_num1=idx1 + 1,
                            line_num2=0,
                            content1=lines1[idx1],
                            content2="",
                            diff_type=DiffType.DELETE
                        ))
                        idx1 += 1
                    else:
                        # Only right side has unmatched line - insertion
                        result.append(DiffLine(
                            line_num1=0,
                            line_num2=idx2 + 1,
                            content1="",
                            content2=lines2[idx2],
                            diff_type=DiffType.INSERT
                        ))
                        idx2 += 1
                
                # Process the matched line
                result.append(DiffLine(
                    line_num1=idx1 + 1,
                    line_num2=idx2 + 1,
                    content1=lines1[idx1],
                    content2=lines2[idx2],
                    diff_type=DiffType.EQUAL
                ))
                idx1 += 1
                idx2 += 1
                match_idx += 1
            else:
                # No more matches, process remaining lines
                if idx1 < len(lines1) and idx2 < len(lines2):
                    result.append(DiffLine(
                        line_num1=idx1 + 1,
                        line_num2=idx2 + 1,
                        content1=lines1[idx1],
                        content2=lines2[idx2],
                        diff_type=DiffType.REPLACE
                    ))
                    idx1 += 1
                    idx2 += 1
                elif idx1 < len(lines1):
                    result.append(DiffLine(
                        line_num1=idx1 + 1,
                        line_num2=0,
                        content1=lines1[idx1],
                        content2="",
                        diff_type=DiffType.DELETE
                    ))
                    idx1 += 1
                else:
                    result.append(DiffLine(
                        line_num1=0,
                        line_num2=idx2 + 1,
                        content1="",
                        content2=lines2[idx2],
                        diff_type=DiffType.INSERT
                    ))
                    idx2 += 1
        
        return result
    
    def compute_inline_diff(self, line1: str, line2: str) -> Tuple[List[Tuple[str, bool]], List[Tuple[str, bool]]]:
        """
        Compute character-level diff for a pair of lines.
        Returns two lists of (text, is_highlighted) tuples.
        """
        if line1 == line2:
            return [(line1, False)], [(line2, False)]
        
        # Find common prefix
        common_prefix_len = 0
        min_len = min(len(line1), len(line2))
        while common_prefix_len < min_len and line1[common_prefix_len] == line2[common_prefix_len]:
            common_prefix_len += 1
        
        # Find common suffix (but don't overlap with prefix)
        common_suffix_len = 0
        while (common_suffix_len < min_len - common_prefix_len and 
               line1[-(common_suffix_len + 1)] == line2[-(common_suffix_len + 1)]):
            common_suffix_len += 1
        
        # Build result for line1
        result1 = []
        if common_prefix_len > 0:
            result1.append((line1[:common_prefix_len], False))
        
        middle1_end = len(line1) - common_suffix_len if common_suffix_len > 0 else len(line1)
        if common_prefix_len < middle1_end:
            result1.append((line1[common_prefix_len:middle1_end], True))
        
        if common_suffix_len > 0:
            result1.append((line1[-common_suffix_len:], False))
        
        # Build result for line2
        result2 = []
        if common_prefix_len > 0:
            result2.append((line2[:common_prefix_len], False))
        
        middle2_end = len(line2) - common_suffix_len if common_suffix_len > 0 else len(line2)
        if common_prefix_len < middle2_end:
            result2.append((line2[common_prefix_len:middle2_end], True))
        
        if common_suffix_len > 0:
            result2.append((line2[-common_suffix_len:], False))
        
        return result1 or [("", False)], result2 or [("", False)]
    
    def get_diff_stats(self, diff_result: List[DiffLine]) -> dict:
        """
        Get statistics about the diff result.
        """
        stats = {
            'total_lines': len(diff_result),
            'equal_lines': 0,
            'inserted_lines': 0,
            'deleted_lines': 0,
            'replaced_lines': 0,
        }
        
        for line in diff_result:
            if line.diff_type == DiffType.EQUAL:
                stats['equal_lines'] += 1
            elif line.diff_type == DiffType.INSERT:
                stats['inserted_lines'] += 1
            elif line.diff_type == DiffType.DELETE:
                stats['deleted_lines'] += 1
            elif line.diff_type == DiffType.REPLACE:
                stats['replaced_lines'] += 1
        
        stats['changed_lines'] = (stats['inserted_lines'] + 
                                  stats['deleted_lines'] + 
                                  stats['replaced_lines'])
        
        if stats['total_lines'] > 0:
            stats['similarity_percentage'] = (stats['equal_lines'] / stats['total_lines']) * 100
        else:
            stats['similarity_percentage'] = 100.0
        
        return stats


def format_diff_for_display(diff_result: List[DiffLine]) -> str:
    """
    Format diff result as a unified diff string for display.
    """
    output = []
    
    for line in diff_result:
        if line.diff_type == DiffType.EQUAL:
            output.append(f"  {line.content1}")
        elif line.diff_type == DiffType.DELETE:
            output.append(f"- {line.content1}")
        elif line.diff_type == DiffType.INSERT:
            output.append(f"+ {line.content2}")
        elif line.diff_type == DiffType.REPLACE:
            output.append(f"- {line.content1}")
            output.append(f"+ {line.content2}")
    
    return "\n".join(output)
