import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    print("Testing imports of new modules...")
    
    # Test SmartRetentionSuggester (68)
    try:
        from app.modules.ai_analysis.smart_retention_suggester import SmartRetentionSuggester, create_smart_retention_suggester
        suggester = create_smart_retention_suggester()
        print("PASS: SmartRetentionSuggester imported and created successfully")
    except Exception as e:
        print(f"FAIL: Failed to import SmartRetentionSuggester: {e}")
        return False
    
    # Test ImpulsiveClearDetector (69)
    try:
        from app.modules.ai_analysis.impulsive_clear_detector import ImpulsiveClearDetector, create_impulsive_clear_detector
        detector = create_impulsive_clear_detector()
        print("PASS: ImpulsiveClearDetector imported and created successfully")
    except Exception as e:
        print(f"FAIL: Failed to import ImpulsiveClearDetector: {e}")
        return False
        
    # Test DeletedSummaryGenerator (70)
    try:
        from app.modules.ai_analysis.deleted_summary_generator import DeletedSummaryGenerator, create_deleted_summary_generator
        generator = create_deleted_summary_generator()
        print("PASS: DeletedSummaryGenerator imported and created successfully")
    except Exception as e:
        print(f"FAIL: Failed to import DeletedSummaryGenerator: {e}")
        return False
        
    # Test QueueAIOrchestrator updated
    try:
        from app.modules.ai_analysis.queue_ai_orchestrator import QueueAIOrchestrator, create_queue_ai_orchestrator
        orchestrator = create_queue_ai_orchestrator()
        print("PASS: QueueAIOrchestrator imported and created successfully")
        print(f"  Modules loaded: {len(orchestrator._modules) if hasattr(orchestrator, '_modules') else 'unknown'}")
    except Exception as e:
        print(f"FAIL: Failed to import QueueAIOrchestrator: {e}")
        return False
        
    return True

def test_basic_functionality():
    print("\nTesting basic functionality...")
    
    # Test SmartRetentionSuggester
    try:
        from app.modules.ai_analysis.smart_retention_suggester import SmartRetentionSuggester
        suggester = SmartRetentionSuggester()
        # Test with empty items
        result = suggester.suggest_items_to_retain([])
        assert result is not None
        print("PASS: SmartRetentionSuggester basic functionality works")
    except Exception as e:
        print(f"FAIL: SmartRetentionSuggester basic functionality failed: {e}")
        return False
        
    # Test ImpulsiveClearDetector
    try:
        from app.modules.ai_analysis.impulsive_clear_detector import ImpulsiveClearDetector
        detector = ImpulsiveClearDetector()
        # Test analysis
        result = detector.analyze_clear_attempt(5, "test")
        assert result is not None
        print("PASS: ImpulsiveClearDetector basic functionality works")
    except Exception as e:
        print(f"FAIL: ImpulsiveClearDetector basic functionality failed: {e}")
        return False
        
    # Test DeletedSummaryGenerator
    try:
        from app.modules.ai_analysis.deleted_summary_generator import DeletedSummaryGenerator
        generator = DeletedSummaryGenerator()
        # Test with empty items
        result = generator.generate_deleted_summary([])
        assert result is not None
        print("PASS: DeletedSummaryGenerator basic functionality works")
    except Exception as e:
        print(f"FAIL: DeletedSummaryGenerator basic functionality failed: {e}")
        return False
        
    return True

if __name__ == "__main__":
    print("=== Testing New IA Modules (68-70) ===")
    if test_imports():
        if test_basic_functionality():
            print("\nSUCCESS: All tests passed!")
            sys.exit(0)
        else:
            print("\nFAILURE: Basic functionality tests failed")
            sys.exit(1)
    else:
        print("\nFAILURE: Import tests failed")
        sys.exit(1)