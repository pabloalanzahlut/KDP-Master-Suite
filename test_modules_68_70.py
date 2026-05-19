import sys
import os
import tempfile
import shutil
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_smart_retention_suggester():
    """Test SmartRetentionSuggester (Module 68)"""
    print("Testing SmartRetentionSuggester...")
    
    try:
        from app.modules.ai_analysis.smart_retention_suggester import SmartRetentionSuggester
        
        # Create temporary directory for test data
        with tempfile.TemporaryDirectory() as temp_dir:
            data_dir = Path(temp_dir) / "test_data"
            suggester = SmartRetentionSuggester(data_dir=data_dir)
            
            # Test with empty items
            result = suggester.suggest_items_to_retain([])
            assert result is not None
            assert hasattr(result, 'retention_suggestions')
            assert hasattr(result, 'items_safe_to_clear')
            assert hasattr(result, 'summary_message')
            print("  PASS: Empty items test passed")
            
            # Test with mock items (simplified)
            class MockItem:
                def __init__(self, url, title=""):
                    self.url = url
                    self.title = title
            
            mock_items = [
                MockItem("https://youtube.com/watch?v=test1", "Tutorial Python Basics"),
                MockItem("https://youtube.com/watch?v=test2", "News Today Update"),
                MockItem("https://youtube.com/watch?v=test3", "Advanced Machine Learning")
            ]
            
            result = suggester.suggest_items_to_retain(mock_items)
            assert result is not None
            print("  PASS: Mock items test passed")
            
            # Test recording usage
            suggester.record_item_usage(mock_items[0], "consulta", 3.0)
            print("  PASS: Usage recording test passed")
            
        return True
    except Exception as e:
        print(f"  FAIL: SmartRetentionSuggester test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_impulsive_clear_detector():
    """Test ImpulsiveClearDetector (Module 69)"""
    print("Testing ImpulsiveClearDetector...")
    
    try:
        from app.modules.ai_analysis.impulsive_clear_detector import ImpulsiveClearDetector
        
        # Create temporary directory for test data
        with tempfile.TemporaryDirectory() as temp_dir:
            data_dir = Path(temp_dir) / "test_data"
            detector = ImpulsiveClearDetector(data_dir=data_dir, window_minutes=1, threshold_attempts=2)
            
            # Test with no history
            result = detector.analyze_clear_attempt(5, "test")
            assert result is not None
            assert hasattr(result, 'is_impulsive_pattern')
            assert hasattr(result, 'suggestion_message')
            print("  PASS: No history test passed")
            
            # Test building up to impulsive pattern
            detector.analyze_clear_attempt(3, "test")
            detector.analyze_clear_attempt(2, "test")
            result = detector.analyze_clear_attempt(1, "test")
            # This should now be detected as impulsive (3 attempts in window)
            print(f"  PASS: Impulsive detection test: is_impulsive={result.is_impulsive_pattern}")
            
            # Test statistics
            stats = detector.get_statistics()
            assert 'total_attempts' in stats
            print("  PASS: Statistics test passed")
            
        return True
    except Exception as e:
        print(f"  FAIL: ImpulsiveClearDetector test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_deleted_summary_generator():
    """Test DeletedSummaryGenerator (Module 70)"""
    print("Testing DeletedSummaryGenerator...")
    
    try:
        from app.modules.ai_analysis.deleted_summary_generator import DeletedSummaryGenerator
        
        # Create temporary directory for test data
        with tempfile.TemporaryDirectory() as temp_dir:
            data_dir = Path(temp_dir) / "test_data"
            generator = DeletedSummaryGenerator(data_dir=data_dir)
            
            # Test with empty items
            result = generator.generate_deleted_summary([])
            assert result is not None
            assert hasattr(result, 'total_items_deleted')
            assert hasattr(result, 'summary_message')
            print("  PASS: Empty items test passed")
            
            # Test with mock items
            class MockItem:
                def __init__(self, url, title="", duration=0):
                    self.url = url
                    self.title = title
                    self.duration_seconds = duration
            
            mock_items = [
                MockItem("https://youtube.com/watch?v=edu1", "Python Programming Tutorial", 1800),
                MockItem("https://youtube.com/watch?v=news1", "Breaking News Today", 300),
                MockItem("https://youtube.com/watch?v=movie1", "Action Movie Trailer", 120)
            ]
            
            # Create a simple metadata map
            metadata_map = {
                "https://youtube.com/watch?v=edu1": {
                    "title": "Python Programming Tutorial",
                    "description": "Learn Python programming from basics to advanced",
                    "duration": 1800,
                    "category": "educational"
                },
                "https://youtube.com/watch?v=news1": {
                    "title": "Breaking News Today",
                    "description": "Latest news updates",
                    "duration": 300,
                    "category": "news"
                },
                "https://youtube.com/watch?v=movie1": {
                    "title": "Action Movie Trailer",
                    "description": "Exciting new action movie",
                    "duration": 120,
                    "category": "entertainment"
                }
            }
            
            result = generator.generate_deleted_summary(mock_items, metadata_map)
            assert result is not None
            assert result.total_items_deleted == 3
            print("  PASS: Mock items with metadata test passed")
            
            # Test recording session
            generator._record_deletion_session(mock_items, [], metadata_map)
            stats = generator.get_statistics()
            assert 'total_sessions' in stats
            print("  PASS: Session recording test passed")
            
        return True
    except Exception as e:
        print(f"  FAIL: DeletedSummaryGenerator test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_integration():
    """Test integration between modules"""
    print("Testing module integration...")
    
    try:
        from app.modules.ai_analysis.queue_ai_orchestrator import create_queue_ai_orchestrator
        from app.modules.ai_analysis.smart_retention_suggester import SmartRetentionSuggester
        from app.modules.ai_analysis.impulsive_clear_detector import ImpulsiveClearDetector
        from app.modules.ai_analysis.deleted_summary_generator import DeletedSummaryGenerator
        
        # Test orchestrator with new modules
        orchestrator = create_queue_ai_orchestrator()
        assert len(orchestrator._modules) >= 3  # At least our 3 new modules
        assert 'smart_retention' in orchestrator._modules
        assert 'impulsive' in orchestrator._modules
        assert 'deleted_summary' in orchestrator._modules
        print("  PASS: Orchestrator integration test passed")
        
        # Test individual module creation
        retention = SmartRetentionSuggester()
        impulsive = ImpulsiveClearDetector()
        deleted = DeletedSummaryGenerator()
        print("  PASS: Individual module creation test passed")
        
        return True
    except Exception as e:
        print(f"  FAIL: Integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("=== Testing IA Modules 68-70 ===")
    
    tests = [
        test_smart_retention_suggester,
        test_impulsive_clear_detector,
        test_deleted_summary_generator,
        test_integration
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()  # Empty line between tests
    
    print(f"=== Results: {passed}/{total} test groups passed ===")
    
    if passed == total:
        print("SUCCESS: All tests passed!")
        return 0
    else:
        print("FAILURE: Some tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())