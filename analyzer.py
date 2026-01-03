"""
Source Code Analyzer Module
This module handles parsing C++ source code, extracting keywords,
user identifiers, and calculating similarity between programs.
"""

import re
import math
from typing import Tuple, List, Dict
from hash_table import KeywordHashTable, HashTable


class SourceCodeAnalyzer:
    """
    Analyzer for C++ source code.
    Extracts keywords, user identifiers, and calculates similarity.
    """
    
    def __init__(self):
        """Initialize the analyzer with keyword hash table."""
        self.keyword_table = KeywordHashTable(use_all_keywords=True)
        self.keywords_set = set(self.keyword_table.get_keyword_list())
    
    def remove_comments(self, code: str) -> str:
        """
        Remove C/C++ style comments from source code.
        Handles both single-line (//) and multi-line (/* */) comments.
        """
        # Remove multi-line comments
        code = re.sub(r'/\*.*?\*/', '', code, flags=re.DOTALL)
        # Remove single-line comments
        code = re.sub(r'//.*?$', '', code, flags=re.MULTILINE)
        return code
    
    def remove_string_literals(self, code: str) -> str:
        """Remove string and character literals from source code."""
        # Remove string literals
        code = re.sub(r'"(?:[^"\\]|\\.)*"', '""', code)
        # Remove character literals
        code = re.sub(r"'(?:[^'\\]|\\.)*'", "''", code)
        return code
    
    def remove_preprocessor_directives(self, code: str) -> str:
        """Remove preprocessor directives (#include, #define, etc.)."""
        return re.sub(r'#.*?$', '', code, flags=re.MULTILINE)
    
    def extract_tokens(self, code: str) -> List[str]:
        """
        Extract all tokens (identifiers and keywords) from source code.
        Returns a list of tokens.
        """
        # Clean the code first
        code = self.remove_comments(code)
        code = self.remove_string_literals(code)
        code = self.remove_preprocessor_directives(code)
        
        # Extract identifiers (words that start with letter or underscore)
        tokens = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]*\b', code)
        return tokens
    
    def count_keywords(self, code: str) -> Dict[str, int]:
        """
        Count occurrences of C++ keywords in the source code.
        Returns a dictionary of keyword frequencies.
        """
        tokens = self.extract_tokens(code)
        keyword_counts = {kw: 0 for kw in self.keywords_set}
        
        for token in tokens:
            if token in self.keywords_set:
                keyword_counts[token] += 1
        
        return keyword_counts
    
    def count_user_identifiers(self, code: str) -> Dict[str, int]:
        """
        Count occurrences of user-defined identifiers in the source code.
        Returns a dictionary of identifier frequencies.
        """
        tokens = self.extract_tokens(code)
        identifier_counts = {}
        
        for token in tokens:
            if token not in self.keywords_set:
                identifier_counts[token] = identifier_counts.get(token, 0) + 1
        
        return identifier_counts
    
    def get_keyword_vector(self, code: str, keywords: List[str] = None) -> List[int]:
        """
        Get keyword frequency vector for the given source code.
        
        Args:
            code: Source code string
            keywords: List of keywords to count (order matters for vector)
                     If None, uses core keywords from problem statement
        
        Returns:
            List of keyword frequencies in the order of keywords list
        """
        if keywords is None:
            keywords = self.keyword_table.get_core_keywords()
        
        counts = self.count_keywords(code)
        return [counts.get(kw, 0) for kw in keywords]
    
    def get_identifier_vector(self, code1: str, code2: str) -> Tuple[List[int], List[int], List[str]]:
        """
        Get identifier frequency vectors for two source codes.
        Uses the union of all identifiers from both codes.
        
        Returns:
            Tuple of (vector1, vector2, identifier_list)
        """
        ids1 = self.count_user_identifiers(code1)
        ids2 = self.count_user_identifiers(code2)
        
        # Get union of all identifiers
        all_identifiers = sorted(set(ids1.keys()) | set(ids2.keys()))
        
        vector1 = [ids1.get(id, 0) for id in all_identifiers]
        vector2 = [ids2.get(id, 0) for id in all_identifiers]
        
        return vector1, vector2, all_identifiers
    
    def calculate_distance(self, vector1: List[int], vector2: List[int]) -> float:
        """
        Calculate Euclidean distance between two vectors.
        s = sqrt(Σ(xi1 - xi2)^2)
        """
        if len(vector1) != len(vector2):
            raise ValueError("Vectors must have the same length")
        
        squared_diff_sum = sum((x1 - x2) ** 2 for x1, x2 in zip(vector1, vector2))
        return math.sqrt(squared_diff_sum)
    
    def calculate_cosine_similarity(self, vector1: List[int], vector2: List[int]) -> float:
        """
        Calculate cosine similarity between two vectors.
        Returns value between 0 and 1 (1 = identical, 0 = completely different)
        """
        if len(vector1) != len(vector2):
            raise ValueError("Vectors must have the same length")
        
        dot_product = sum(x1 * x2 for x1, x2 in zip(vector1, vector2))
        magnitude1 = math.sqrt(sum(x ** 2 for x in vector1))
        magnitude2 = math.sqrt(sum(x ** 2 for x in vector2))
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        
        return dot_product / (magnitude1 * magnitude2)
    
    def calculate_similarity_percentage(self, vector1: List[int], vector2: List[int]) -> float:
        """
        Calculate similarity percentage based on normalized distance.
        Returns value between 0 and 100 (100 = identical)
        """
        distance = self.calculate_distance(vector1, vector2)
        max_magnitude = max(
            math.sqrt(sum(x ** 2 for x in vector1)),
            math.sqrt(sum(x ** 2 for x in vector2))
        )
        
        if max_magnitude == 0:
            return 100.0 if distance == 0 else 0.0
        
        normalized_distance = distance / max_magnitude
        similarity = max(0, 100 * (1 - normalized_distance))
        return similarity
    
    def analyze_similarity(self, code1: str, code2: str, 
                          use_all_keywords: bool = False,
                          include_identifiers: bool = True,
                          identifier_weight: float = 0.3) -> dict:
        """
        Comprehensive similarity analysis between two source codes.
        
        Args:
            code1: First source code
            code2: Second source code
            use_all_keywords: Use all C++ keywords or just core ones
            include_identifiers: Include user identifiers in analysis
            identifier_weight: Weight for identifier similarity (0-1)
        
        Returns:
            Dictionary with analysis results
        """
        # Get keywords list
        if use_all_keywords:
            keywords = self.keyword_table.get_keyword_list()
        else:
            keywords = self.keyword_table.get_core_keywords()
        
        # Get keyword vectors
        kw_vector1 = self.get_keyword_vector(code1, keywords)
        kw_vector2 = self.get_keyword_vector(code2, keywords)
        
        # Calculate keyword-based metrics
        kw_distance = self.calculate_distance(kw_vector1, kw_vector2)
        kw_cosine = self.calculate_cosine_similarity(kw_vector1, kw_vector2)
        kw_similarity = self.calculate_similarity_percentage(kw_vector1, kw_vector2)
        
        result = {
            'keywords': keywords,
            'keyword_vector1': kw_vector1,
            'keyword_vector2': kw_vector2,
            'keyword_distance': kw_distance,
            'keyword_cosine_similarity': kw_cosine,
            'keyword_similarity_percentage': kw_similarity,
            'keyword_counts1': dict(zip(keywords, kw_vector1)),
            'keyword_counts2': dict(zip(keywords, kw_vector2)),
        }
        
        # Include identifier analysis if requested
        if include_identifiers:
            id_vector1, id_vector2, identifiers = self.get_identifier_vector(code1, code2)
            
            if identifiers:
                id_distance = self.calculate_distance(id_vector1, id_vector2)
                id_cosine = self.calculate_cosine_similarity(id_vector1, id_vector2)
                id_similarity = self.calculate_similarity_percentage(id_vector1, id_vector2)
            else:
                id_distance = 0.0
                id_cosine = 1.0
                id_similarity = 100.0
            
            result.update({
                'identifiers': identifiers,
                'identifier_vector1': id_vector1,
                'identifier_vector2': id_vector2,
                'identifier_distance': id_distance,
                'identifier_cosine_similarity': id_cosine,
                'identifier_similarity_percentage': id_similarity,
            })
            
            # Combined similarity
            keyword_weight = 1 - identifier_weight
            combined_similarity = (
                keyword_weight * kw_similarity + 
                identifier_weight * id_similarity
            )
            result['combined_similarity'] = combined_similarity
        else:
            result['combined_similarity'] = kw_similarity
        
        return result
    
    def get_line_by_line_comparison(self, code1: str, code2: str) -> List[dict]:
        """
        Compare two source codes line by line.
        Returns list of line comparison results.
        """
        lines1 = code1.splitlines()
        lines2 = code2.splitlines()
        
        max_lines = max(len(lines1), len(lines2))
        comparison = []
        
        for i in range(max_lines):
            line1 = lines1[i] if i < len(lines1) else ""
            line2 = lines2[i] if i < len(lines2) else ""
            
            if line1 == line2:
                status = "equal"
            elif line1.strip() == line2.strip():
                status = "whitespace_diff"
            else:
                status = "different"
            
            comparison.append({
                'line_number': i + 1,
                'line1': line1,
                'line2': line2,
                'status': status
            })
        
        return comparison
    
    def find_common_blocks(self, code1: str, code2: str, min_lines: int = 2) -> List[dict]:
        """
        Find common code blocks between two source codes.
        Uses a simple line-based approach.
        """
        lines1 = [line.strip() for line in code1.splitlines()]
        lines2 = [line.strip() for line in code2.splitlines()]
        
        common_blocks = []
        
        for i, line1 in enumerate(lines1):
            if not line1:  # Skip empty lines
                continue
            
            for j, line2 in enumerate(lines2):
                if line1 == line2:
                    # Found a match, try to extend it
                    block_length = 1
                    while (i + block_length < len(lines1) and 
                           j + block_length < len(lines2) and
                           lines1[i + block_length] == lines2[j + block_length]):
                        block_length += 1
                    
                    if block_length >= min_lines:
                        common_blocks.append({
                            'start_line1': i + 1,
                            'start_line2': j + 1,
                            'length': block_length,
                            'content': '\n'.join(lines1[i:i + block_length])
                        })
        
        # Remove overlapping blocks (keep longest)
        common_blocks.sort(key=lambda x: x['length'], reverse=True)
        filtered_blocks = []
        used_lines1 = set()
        used_lines2 = set()
        
        for block in common_blocks:
            lines1_range = set(range(block['start_line1'], 
                                    block['start_line1'] + block['length']))
            lines2_range = set(range(block['start_line2'], 
                                    block['start_line2'] + block['length']))
            
            if not (lines1_range & used_lines1) and not (lines2_range & used_lines2):
                filtered_blocks.append(block)
                used_lines1.update(lines1_range)
                used_lines2.update(lines2_range)
        
        return filtered_blocks


def format_vector(vector: List[int], keywords: List[str]) -> str:
    """Format a vector with keywords for display."""
    pairs = [f"{kw}:{count}" for kw, count in zip(keywords, vector)]
    return "[" + ", ".join(pairs) + "]"


def interpret_similarity(similarity: float) -> str:
    """Interpret similarity percentage into human-readable description."""
    if similarity >= 95:
        return "Nearly Identical - Very High Similarity"
    elif similarity >= 80:
        return "Very Similar - High Similarity"
    elif similarity >= 60:
        return "Moderately Similar"
    elif similarity >= 40:
        return "Somewhat Different"
    elif similarity >= 20:
        return "Quite Different"
    else:
        return "Very Different - Low Similarity"
