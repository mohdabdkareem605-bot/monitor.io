import hashlib
from typing import Dict, Any, List, Union

class ContentHashFingerprinter:
    """
    Implements content hash fingerprinting techniques for change detection.
    
    Content hash fingerprinting generates SHA-256 hashes of normalized content,
    providing efficient exact match comparisons but may trigger false positives
    for minor text changes.
    """
    
    def __init__(self):
        self.normalize_content = True
    
    def set_normalization(self, normalize: bool):
        """
        Configure whether to normalize content before hashing.
        
        Args:
            normalize (bool): Whether to normalize content before hashing
        """
        self.normalize_content = normalize
    
    def _normalize_content(self, content: str) -> str:
        """
        Normalize content by removing extra whitespace and converting to lowercase.
        
        Args:
            content (str): Content to normalize
            
        Returns:
            str: Normalized content
        """
        if not self.normalize_content:
            return content
            
        # Remove extra whitespace
        normalized = ' '.join(content.split())
        # Convert to lowercase
        normalized = normalized.lower()
        
        return normalized
    
    def generate_fingerprint(self, content: str) -> str:
        """
        Generate a content hash fingerprint from the provided content.
        
        Args:
            content (str): Content to hash
            
        Returns:
            str: SHA-256 hash of the content
        """
        # Normalize content if configured
        normalized_content = self._normalize_content(content)
        
        # Generate SHA-256 hash
        hash_obj = hashlib.sha256(normalized_content.encode('utf-8'))
        
        return hash_obj.hexdigest()
    
    def generate_fingerprints_batch(self, contents: List[str]) -> Dict[str, str]:
        """
        Generate fingerprints for a batch of content strings.
        
        Args:
            contents (List[str]): List of content strings to hash
            
        Returns:
            Dict[str, str]: Dictionary mapping content to its fingerprint
        """
        fingerprints = {}
        
        for content in contents:
            fingerprint = self.generate_fingerprint(content)
            fingerprints[content] = fingerprint
        
        return fingerprints
    
    def compare_fingerprints(self, previous_fingerprints: Dict[str, str], 
                             current_fingerprints: Dict[str, str]) -> Dict[str, List[str]]:
        """
        Compare two sets of fingerprints to identify new, removed, and unchanged content.
        
        Args:
            previous_fingerprints (Dict[str, str]): Previous fingerprints
            current_fingerprints (Dict[str, str]): Current fingerprints
            
        Returns:
            Dict[str, List[str]]: Dictionary with 'new', 'removed', and 'unchanged' content
        """
        result = {
            'new': [],
            'removed': [],
            'unchanged': []
        }
        
        # Find new content
        for content, fingerprint in current_fingerprints.items():
            if fingerprint not in previous_fingerprints.values():
                result['new'].append(content)
            else:
                result['unchanged'].append(content)
        
        # Find removed content
        for content, fingerprint in previous_fingerprints.items():
            if fingerprint not in current_fingerprints.values():
                result['removed'].append(content)
        
        return result