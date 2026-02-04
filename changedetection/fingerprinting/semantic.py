import hashlib
from typing import Dict, Any, Optional, List, Union

class SemanticFingerprinter:
    """
    Implements semantic fingerprinting techniques for change detection.
    
    Semantic fingerprinting creates composite keys from article attributes
    like title, URL, and timestamp, making it resilient to minor HTML changes.
    """
    
    def __init__(self):
        self.attributes = []
    
    def configure_attributes(self, attributes: List[str]):
        """
        Configure which attributes to use for fingerprinting.
        
        Args:
            attributes (List[str]): List of attribute names to use for fingerprinting
        """
        self.attributes = attributes
    
    def generate_fingerprint(self, element_data: Dict[str, Any]) -> str:
        """
        Generate a semantic fingerprint from element data.
        
        Args:
            element_data (Dict[str, Any]): Dictionary containing element attributes
            
        Returns:
            str: A composite key fingerprint
        """
        # Create a composite key from available attributes
        composite_parts = []
        
        # If no attributes configured, use all available
        attrs_to_use = self.attributes if self.attributes else element_data.keys()
        
        for attr in attrs_to_use:
            if attr in element_data and element_data[attr]:
                # Normalize and add to composite parts
                value = str(element_data[attr]).strip().lower()
                if value:
                    composite_parts.append(value)
        
        # Join all parts with a separator
        composite_key = "|".join(composite_parts)
        
        return composite_key
    
    def generate_fingerprints_batch(self, elements_data: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """
        Generate fingerprints for a batch of elements.
        
        Args:
            elements_data (List[Dict[str, Any]]): List of dictionaries containing element attributes
            
        Returns:
            Dict[str, Dict[str, Any]]: Dictionary mapping fingerprints to original element data
        """
        fingerprints = {}
        
        for element in elements_data:
            fingerprint = self.generate_fingerprint(element)
            fingerprints[fingerprint] = element
        
        return fingerprints
    
    def compare_fingerprints(self, previous_fingerprints: Dict[str, Any], 
                             current_fingerprints: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Compare two sets of fingerprints to identify new, removed, and unchanged elements.
        
        Args:
            previous_fingerprints (Dict[str, Any]): Previous fingerprints
            current_fingerprints (Dict[str, Any]): Current fingerprints
            
        Returns:
            Dict[str, List[Dict[str, Any]]]: Dictionary with 'new', 'removed', and 'unchanged' elements
        """
        result = {
            'new': [],
            'removed': [],
            'unchanged': []
        }
        
        # Find new elements
        for fingerprint, element in current_fingerprints.items():
            if fingerprint not in previous_fingerprints:
                result['new'].append(element)
            else:
                result['unchanged'].append(element)
        
        # Find removed elements
        for fingerprint, element in previous_fingerprints.items():
            if fingerprint not in current_fingerprints:
                result['removed'].append(element)
        
        return result