"""Health checks and setup guidance for Ollama."""

import ollama
from typing import List


class OllamaHealthCheck:
    """Ollama availability and setup checks."""
    
    @staticmethod
    def is_available() -> bool:
        """
        Check if Ollama is running and accessible.
        
        Returns:
            True if Ollama is available
        """
        try:
            ollama.list()
            return True
        except Exception:
            return False
    
    @staticmethod
    def model_exists(model_name: str) -> bool:
        """
        Check if specific model is pulled.
        
        Args:
            model_name: Model name to check (e.g., 'llava:7b')
            
        Returns:
            True if model exists locally
        """
        try:
            response = ollama.list()
            # Ollama returns an object with .models attribute
            model_list = response.models if hasattr(response, 'models') else response.get('models', [])
            
            # Check for match
            for m in model_list:
                # Handle both object and dict formats
                m_name = m.model if hasattr(m, 'model') else m.get('name', '')
                if model_name in m_name or m_name.startswith(model_name):
                    return True
            return False
        except Exception as e:
            print(f"Error checking model: {e}")
            return False
    
    @staticmethod
    def list_available_models() -> List[str]:
        """
        List all locally available models.
        
        Returns:
            List of model names
        """
        try:
            response = ollama.list()
            model_list = response.models if hasattr(response, 'models') else response.get('models', [])
            return [m.model if hasattr(m, 'model') else m.get('name', '') for m in model_list]
        except:
            return []
    
    @staticmethod
    def suggest_setup(model_name: str = 'llava:7b'):
        """
        Provide setup instructions.
        
        Args:
            model_name: Recommended model to suggest
        """
        print("\n" + "="*50)
        print("Ollama Setup Required")
        print("="*50)
        print("\n1. Ensure Ollama is running:")
        print("   ollama serve")
        print(f"\n2. Pull a multimodal model:")
        print(f"   ollama pull {model_name}")
        print("\n3. Verify it's available:")
        print("   ollama list")
        print("\nRecommended models:")
        print("  - llava:7b (balanced, 4GB)")
        print("  - llava-phi3 (fast, 2GB, CPU-friendly)")
        print("  - llava:13b (best quality, 8GB)")
        print("="*50 + "\n")
    
    @staticmethod
    def get_multimodal_models() -> List[str]:
        """
        Get list of multimodal models from available models.
        
        Returns:
            List of multimodal model names
        """
        try:
            all_models = OllamaHealthCheck.list_available_models()
            # Filter for known multimodal models
            multimodal_keywords = ['llava', 'bakllava', 'vision']
            return [m for m in all_models if any(kw in m.lower() for kw in multimodal_keywords)]
        except:
            return []
