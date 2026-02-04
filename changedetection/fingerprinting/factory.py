from typing import Dict, Any, Optional, Union
from .content_hash import ContentHashFingerprinter
from .semantic import SemanticFingerprinter

class FingerprinterFactory:
    """
    Factory class for creating fingerprinters based on type and configuration.
    
    This factory simplifies the creation and configuration of different fingerprinting
    techniques used for change detection.
    """
    
    @staticmethod
    def create(fingerprinter_type: str, config: Optional[Dict[str, Any]] = None) -> Union[ContentHashFingerprinter, SemanticFingerprinter]:
        """
        Create and configure a fingerprinter based on the specified type and configuration.
        
        Args:
            fingerprinter_type (str): Type of fingerprinter to create ('content_hash' or 'semantic')
            config (Dict[str, Any], optional): Configuration options for the fingerprinter
            
        Returns:
            Union[ContentHashFingerprinter, SemanticFingerprinter]: Configured fingerprinter instance
            
        Raises:
            ValueError: If an unsupported fingerprinter type is specified
        """
        config = config or {}
        
        if fingerprinter_type == 'content_hash':
            fingerprinter = ContentHashFingerprinter()
            if 'normalize' in config:
                fingerprinter.set_normalization(config['normalize'])
            return fingerprinter
            
        elif fingerprinter_type == 'semantic':
            fingerprinter = SemanticFingerprinter()
            if 'attributes' in config:
                fingerprinter.configure_attributes(config['attributes'])
            return fingerprinter
            
        else:
            raise ValueError(f"Unsupported fingerprinter type: {fingerprinter_type}")