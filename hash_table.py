"""
Hash Table Implementation for C++ Keyword Storage and Counting
This module implements a custom hash table specifically designed for
storing C++ keywords and counting their occurrences in source code.
"""

class HashNode:
    """Node for hash table using chaining for collision resolution."""
    
    def __init__(self, key: str, value: int = 0):
        self.key = key
        self.value = value
        self.next = None


class HashTable:
    """
    Hash table implementation using chaining for collision resolution.
    Designed for storing C++ keywords and counting their frequencies.
    """
    
    def __init__(self, size: int = 53):
        """
        Initialize hash table with given size.
        Using a prime number for better distribution.
        """
        self.size = size
        self.table = [None] * size
        self.count = 0
    
    def _hash(self, key: str) -> int:
        """
        Hash function using polynomial rolling hash.
        This provides good distribution for string keys.
        """
        hash_value = 0
        prime = 31
        for i, char in enumerate(key):
            hash_value += ord(char) * (prime ** i)
        return hash_value % self.size
    
    def insert(self, key: str, value: int = 0) -> None:
        """Insert a key-value pair into the hash table."""
        index = self._hash(key)
        
        if self.table[index] is None:
            self.table[index] = HashNode(key, value)
            self.count += 1
        else:
            # Handle collision using chaining
            current = self.table[index]
            while current:
                if current.key == key:
                    current.value = value
                    return
                if current.next is None:
                    break
                current = current.next
            current.next = HashNode(key, value)
            self.count += 1
    
    def get(self, key: str) -> int:
        """Get the value for a given key. Returns 0 if not found."""
        index = self._hash(key)
        current = self.table[index]
        
        while current:
            if current.key == key:
                return current.value
            current = current.next
        return 0
    
    def contains(self, key: str) -> bool:
        """Check if a key exists in the hash table."""
        index = self._hash(key)
        current = self.table[index]
        
        while current:
            if current.key == key:
                return True
            current = current.next
        return False
    
    def increment(self, key: str) -> bool:
        """
        Increment the count for a given key.
        Returns True if key exists and was incremented, False otherwise.
        """
        index = self._hash(key)
        current = self.table[index]
        
        while current:
            if current.key == key:
                current.value += 1
                return True
            current = current.next
        return False
    
    def reset_counts(self) -> None:
        """Reset all counts to zero."""
        for i in range(self.size):
            current = self.table[i]
            while current:
                current.value = 0
                current = current.next
    
    def get_all_items(self) -> list:
        """Get all key-value pairs as a list of tuples."""
        items = []
        for i in range(self.size):
            current = self.table[i]
            while current:
                items.append((current.key, current.value))
                current = current.next
        return items
    
    def get_frequency_vector(self, key_order: list) -> list:
        """
        Get frequency vector in the order of given keys.
        Used for similarity calculation.
        """
        return [self.get(key) for key in key_order]
    
    def __str__(self) -> str:
        """String representation of the hash table."""
        items = self.get_all_items()
        return f"HashTable({dict(items)})"
    
    def __repr__(self) -> str:
        return self.__str__()


class KeywordHashTable(HashTable):
    """
    Specialized hash table for C++ keywords.
    Pre-populated with all C++ keywords.
    """
    
    # Complete list of C++ keywords
    CPP_KEYWORDS = [
        # Basic keywords from the problem
        "void", "int", "for", "char", "if", "else", "while", "do", "break", "class",
        # Additional C++ keywords
        "auto", "bool", "case", "catch", "const", "continue", "default", "delete",
        "double", "dynamic_cast", "enum", "explicit", "export", "extern", "false",
        "float", "friend", "goto", "inline", "long", "mutable", "namespace", "new",
        "operator", "private", "protected", "public", "register", "reinterpret_cast",
        "return", "short", "signed", "sizeof", "static", "static_cast", "struct",
        "switch", "template", "this", "throw", "true", "try", "typedef", "typeid",
        "typename", "union", "unsigned", "using", "virtual", "volatile", "wchar_t",
        # C++11 and later keywords
        "alignas", "alignof", "char16_t", "char32_t", "constexpr", "decltype",
        "noexcept", "nullptr", "static_assert", "thread_local", "override", "final",
        # C++20 keywords
        "concept", "requires", "co_await", "co_return", "co_yield", "consteval",
        "constinit", "char8_t"
    ]
    
    # Core keywords for basic similarity comparison (from problem statement)
    CORE_KEYWORDS = [
        "void", "int", "for", "char", "if", "else", "while", "do", "break", "class"
    ]
    
    def __init__(self, use_all_keywords: bool = True):
        """
        Initialize keyword hash table.
        
        Args:
            use_all_keywords: If True, use all C++ keywords. 
                            If False, use only core keywords from problem.
        """
        super().__init__(size=97)  # Prime number for better distribution
        self.keywords = self.CPP_KEYWORDS if use_all_keywords else self.CORE_KEYWORDS
        
        # Pre-populate with all keywords
        for keyword in self.keywords:
            self.insert(keyword, 0)
    
    def get_keyword_list(self) -> list:
        """Get the list of keywords being tracked."""
        return self.keywords.copy()
    
    def get_core_keywords(self) -> list:
        """Get the core keywords from the problem statement."""
        return self.CORE_KEYWORDS.copy()
