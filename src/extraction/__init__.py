"""
Package extraction for NLP/IR RAG Project.
"""
from .extractor import CorpusExtractor
from .digital_parser import DigitalParser
from .ocr_engine import OCREngine
from .legal_structure import LegalStructureParser

__all__ = ["CorpusExtractor", "DigitalParser", "OCREngine", "LegalStructureParser"]
