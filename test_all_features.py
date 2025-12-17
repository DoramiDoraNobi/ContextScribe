#!/usr/bin/env python3
"""
ContextScribe - Comprehensive Feature Test
Tests all features from Phase 1-4.
"""

import sys
import os

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def print_header(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")

def print_result(name, success, details=""):
    status = "[PASS]" if success else "[FAIL]"
    print(f"{status} | {name}")
    if details:
        print(f"       -> {details[:100]}...")


def test_imports():
    """Test all module imports."""
    print_header("1. IMPORT TESTS")
    
    modules = [
        ("core.style_profile", "StyleProfile"),
        ("core.style_profile_v2", "StyleProfileV2"),
        ("core.extractor", "StyleExtractor"),
        ("core.deep_extractor", "DeepExtractor"),
        ("core.generator", "StyleGenerator"),
        ("core.contextual_generator", "ContextualGenerator, GenerationContext"),
        ("core.style_transfer", "StyleTransferEngine"),
        ("core.multi_blender", "MultiBlender"),
        ("core.style_dna", "StyleDNA, StyleDNAAnalyzer"),
        ("core.audience_adapter", "AudienceAdapter"),
        ("core.style_coach", "StyleCoach"),
        ("core.consistency_checker", "ConsistencyChecker"),
        ("core.refinement_engine", "RefinementEngine"),
        ("core.example_learner", "ExampleLearner"),
        ("core.blending_config", "BlendingConfig"),
        ("core.analyzer", "StyleAnalyzer"),
    ]
    
    all_pass = True
    for module, classes in modules:
        try:
            exec(f"from {module} import {classes}")
            print_result(f"{module}", True, classes)
        except Exception as e:
            print_result(f"{module}", False, str(e))
            all_pass = False
    
    return all_pass

def test_style_profile_v2():
    """Test StyleProfileV2 creation and serialization."""
    print_header("2. STYLE PROFILE V2 TEST")
    
    try:
        from core.style_profile_v2 import StyleProfileV2
        
        # Create a profile
        profile = StyleProfileV2(
            name="test_profile",
            tone="casual and friendly",
            voice="first-person, personal",
            sentence_complexity="simple and direct",
            avg_sentence_length="short and punchy",
            vocabulary_level="accessible",
            formatting_style="short paragraphs",
            unique_patterns=["uses 'btw'", "casual tone"],
            emotional_range="moderate",
            humor_style="dry wit",
            irony_level="occasional irony",
            paragraph_length="short",
            opening_style="hook question",
            closing_style="call to action",
            transition_patterns=["So", "Anyway", "The thing is"],
            cultural_references="tech industry",
            temporal_awareness="current events",
            assumed_reader_knowledge="intermediate",
            summary="A casual, tech-savvy writing style"
        )
        
        print_result("Create StyleProfileV2", True, f"Name: {profile.name}")
        
        # Test to_prompt_string
        prompt_str = profile.to_prompt_string()
        print_result("to_prompt_string()", True, prompt_str[:80])
        
        # Test save
        try:
            path = profile.save()
            print_result("save()", True, path)
        except Exception as e:
            print_result("save()", False, str(e))
        
        return True
    except Exception as e:
        print_result("StyleProfileV2 Test", False, str(e))
        return False

def test_generation_context():
    """Test GenerationContext model."""
    print_header("3. GENERATION CONTEXT TEST")
    
    try:
        from core.contextual_generator import GenerationContext
        
        # Create context for LinkedIn
        context = GenerationContext(
            platform="linkedin",
            purpose="inspire",
            target_length="medium",
            urgency="normal",
            include_cta=True,
            emoji_usage="minimal"
        )
        
        print_result("Create GenerationContext", True, f"Platform: {context.platform}")
        print_result("to_prompt_string()", True, context.to_prompt_string()[:80])
        
        return True
    except Exception as e:
        print_result("GenerationContext Test", False, str(e))
        return False

def test_library_profiles():
    """Test loading pre-built profiles."""
    print_header("4. LIBRARY PROFILES TEST")
    
    import os
    import json
    
    authors_dir = os.path.join(os.path.dirname(__file__), "library", "authors")
    audiences_dir = os.path.join(os.path.dirname(__file__), "library", "audiences")
    genres_dir = os.path.join(os.path.dirname(__file__), "library", "genres")
    
    all_pass = True
    
    # Test authors
    for fname in os.listdir(authors_dir):
        if fname.endswith(".json"):
            try:
                with open(os.path.join(authors_dir, fname), "r") as f:
                    data = json.load(f)
                print_result(f"Author: {fname}", True, f"Name: {data.get('name', 'N/A')}")
            except Exception as e:
                print_result(f"Author: {fname}", False, str(e))
                all_pass = False
    
    # Test audiences
    for fname in os.listdir(audiences_dir):
        if fname.endswith(".json"):
            try:
                with open(os.path.join(audiences_dir, fname), "r") as f:
                    data = json.load(f)
                print_result(f"Audience: {fname}", True, f"Name: {data.get('name', 'N/A')}")
            except Exception as e:
                print_result(f"Audience: {fname}", False, str(e))
                all_pass = False
    
    # Test genres
    for fname in os.listdir(genres_dir):
        if fname.endswith(".json"):
            try:
                with open(os.path.join(genres_dir, fname), "r") as f:
                    data = json.load(f)
                print_result(f"Genre: {fname}", True, f"Name: {data.get('name', 'N/A')}")
            except Exception as e:
                print_result(f"Genre: {fname}", False, str(e))
                all_pass = False
    
    return all_pass

def test_blending_config():
    """Test BlendingConfig model."""
    print_header("5. BLENDING CONFIG TEST")
    
    try:
        from core.blending_config import BlendingConfig
        
        config = BlendingConfig(
            tone_source="mixed",
            tone_weight_a=0.7,
            voice_source="A",
            vocabulary_source="B",
            sentence_structure_source="A",
            use_patterns_from="both"
        )
        
        print_result("Create BlendingConfig", True, f"Tone weight A: {config.tone_weight_a}")
        
        instructions = config.to_instructions("My Style", "Tere Liye")
        print_result("to_instructions()", True, instructions[:80])
        
        return True
    except Exception as e:
        print_result("BlendingConfig Test", False, str(e))
        return False

def test_style_dna():
    """Test StyleDNA model."""
    print_header("6. STYLE DNA TEST")
    
    try:
        from core.style_dna import StyleDNA
        
        dna = StyleDNA(
            formality_score=65,
            complexity_index=40,
            emotion_density=75,
            vocabulary_richness=60,
            sentence_length_avg=15,
            metaphor_usage=80,
            humor_level=30
        )
        
        print_result("Create StyleDNA", True, f"Formality: {dna.formality_score}")
        
        radar = dna.to_radar_data()
        print_result("to_radar_data()", True, f"Labels: {radar['labels'][:3]}")
        
        # Test comparison
        dna2 = StyleDNA(
            formality_score=30,
            complexity_index=80,
            emotion_density=40,
            vocabulary_richness=90,
            sentence_length_avg=25,
            metaphor_usage=20,
            humor_level=70
        )
        
        diff = dna.compare(dna2)
        print_result("compare()", True, f"Total distance: {diff['total_distance']}")
        
        return True
    except Exception as e:
        print_result("StyleDNA Test", False, str(e))
        return False

def run_all_tests():
    """Run all tests and report summary."""
    print("\n" + "="*60)
    print("  CONTEXTSCRIBE - COMPREHENSIVE FEATURE TEST")
    print("="*60)
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("StyleProfileV2", test_style_profile_v2()))
    results.append(("GenerationContext", test_generation_context()))
    results.append(("Library Profiles", test_library_profiles()))
    results.append(("BlendingConfig", test_blending_config()))
    results.append(("StyleDNA", test_style_dna()))
    
    # Summary
    print_header("SUMMARY")
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for name, result in results:
        print(f"{'✅' if result else '❌'} {name}")
    
    print(f"\n{'='*60}")
    print(f"  RESULT: {passed}/{total} test suites passed")
    print(f"{'='*60}\n")
    
    if passed == total:
        print("🎉 All tests passed! ContextScribe is ready to use.")
    else:
        print("⚠️ Some tests failed. Check the output above for details.")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
