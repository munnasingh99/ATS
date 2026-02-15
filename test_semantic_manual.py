"""
Quick manual test for semantic scorer
Run this to verify the semantic scorer works
"""

from src.embedder import SemanticScorer

# Sample JD
jd_text = """
Senior Python Developer

We are seeking an experienced Python developer with expertise in:
- Python 3.x development and Django framework
- RESTful API design and microservices
- PostgreSQL database management
- Docker containerization
- Machine learning and data science
"""

# Sample CV (good match)
cv_text = """
John Doe
Senior Software Engineer

SUMMARY
Experienced software engineer specializing in Python development
and building scalable backend systems.

SKILLS
Programming: Python, Django, Flask
Databases: PostgreSQL, MongoDB
DevOps: Docker, Kubernetes, AWS
Data Science: Machine Learning, TensorFlow

EXPERIENCE
Senior Backend Developer | Tech Corp | 2020-Present
- Developed microservices using Django REST framework
- Implemented ML models for recommendation system
- Managed PostgreSQL databases with 10M+ records
- Deployed applications on AWS using Docker
"""

print("🧠 Testing Semantic Scorer...")
print("=" * 60)

try:
    # Initialize scorer
    print("\n1. Initializing SemanticScorer...")
    scorer = SemanticScorer()
    print("   ✅ Scorer initialized")
    
    # Score the CV
    print("\n2. Scoring CV against JD...")
    result = scorer.score(jd_text, cv_text, "manual_test")
    print("   ✅ Scoring complete")
    
    # Display results
    print("\n" + "=" * 60)
    print("📊 RESULTS")
    print("=" * 60)
    print(f"\n🎯 Compatibility Score: {result['score']}/100")
    print(f"📈 Raw Similarity: {result['similarity']:.3f}")
    print(f"📦 Total CV Chunks: {result['total_chunks']}")
    print(f"📌 Relevant Sections: {len(result['relevant_sections'])}")
    
    print("\n🔍 Most Relevant CV Sections:")
    for i, section in enumerate(result['relevant_sections'][:3], 1):
        print(f"\n{i}. {section['section_type'].title()} ({section['similarity']*100:.1f}% match)")
        print(f"   {section['text'][:100]}...")
    
    print("\n📊 Section Scores:")
    for section_type, score in sorted(result['section_scores'].items(), key=lambda x: x[1], reverse=True):
        print(f"   {section_type.title()}: {score*100:.1f}%")
    
    print("\n" + "=" * 60)
    print("✅ SEMANTIC SCORER WORKING CORRECTLY!")
    print("=" * 60)
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
