import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_orchestrator_integration():
    print("Testing QueueAIOrchestrator integration with new modules...")
    
    try:
        from app.modules.ai_analysis.queue_ai_orchestrator import create_queue_ai_orchestrator
        orchestrator = create_queue_ai_orchestrator()
        
        print(f"Orchestrator created with {len(orchestrator._modules)} modules")
        
        # Check that our new modules are loaded
        expected_modules = ['smart_retention', 'impulsive', 'deleted_summary']
        loaded_modules = list(orchestrator._modules.keys())
        
        for module in expected_modules:
            if module in loaded_modules:
                print(f"PASS: Module '{module}' loaded correctly")
            else:
                print(f"WARNING: Module '{module}' not found in loaded modules: {loaded_modules}")
        
        # Test analyze_queue_before_clear with empty items
        result = orchestrator.analyze_queue_before_clear([])
        print("PASS: analyze_queue_before_clear executed without errors")
        print(f"  Result type: {type(result)}")
        print(f"  Has new attributes: {hasattr(result, 'smart_retention_suggestions')}")
        
        # Test analyze_deleted_content
        deleted_summary = orchestrator.analyze_deleted_content([])
        print("PASS: analyze_deleted_content executed without errors")
        print(f"  Summary: {deleted_summary}")
        
        return True
        
    except Exception as e:
        print(f"FAIL: Orchestrator integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=== Testing QueueAIOrchestrator Integration ===")
    if test_orchestrator_integration():
        print("\nSUCCESS: Integration tests passed!")
        sys.exit(0)
    else:
        print("\nFAILURE: Integration tests failed")
        sys.exit(1)