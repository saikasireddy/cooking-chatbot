"""
Create demo user with sample data.
Useful for testing and demonstrations.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from db.database import SessionLocal
from db.models import User, UserProfile, UserPantry
from auth.security import get_password_hash
from loguru import logger


def create_demo_user():
    """Create a demo user with profile and pantry data."""
    logger.info("=" * 60)
    logger.info("Demo User Creation Script")
    logger.info("=" * 60)

    db = SessionLocal()

    try:
        # Check if demo user already exists
        existing_user = db.query(User).filter(User.email == "demo@cookingapp.com").first()
        if existing_user:
            logger.warning("\n⚠️  Demo user already exists!")
            logger.info(f"Email: demo@cookingapp.com")
            logger.info(f"User ID: {existing_user.id}")

            response = input("\nDelete and recreate? (y/N): ")
            if response.lower() != 'y':
                logger.info("Aborted.")
                return

            # Delete existing user (cascade will delete profile and pantry)
            db.delete(existing_user)
            db.commit()
            logger.info("✅ Existing demo user deleted")

        # Create demo user
        logger.info("\n👤 Creating demo user...")
        demo_user = User(
            email="demo@cookingapp.com",
            hashed_password=get_password_hash("demo123"),
            full_name="Demo User",
            is_active=True
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)

        logger.info(f"✅ User created (ID: {demo_user.id})")

        # Create demo profile
        logger.info("📋 Creating user profile...")
        demo_profile = UserProfile(
            user_id=demo_user.id,
            age=30,
            sex="M",
            height_cm=175.0,
            weight_kg=75.0,
            activity_level="moderate",
            goal="maintain",
            diet_type="omnivore",
            breakfast_calories=400.0,
            lunch_calories=600.0,
            dinner_calories=700.0,
            protein_target_g=150.0,
            carb_target_g=200.0,
            fat_target_g=60.0,
            allergies="none",
            excluded_ingredients="",
            cuisine_preferences="Italian, Asian, American"
        )
        db.add(demo_profile)
        db.commit()

        logger.info("✅ Profile created")

        # Create demo pantry items
        logger.info("🥘 Creating pantry items...")
        demo_pantry_items = [
            UserPantry(user_id=demo_user.id, ingredient="chicken breast", quantity=1.5, unit="kg"),
            UserPantry(user_id=demo_user.id, ingredient="rice", quantity=2.0, unit="kg"),
            UserPantry(user_id=demo_user.id, ingredient="pasta", quantity=1.0, unit="kg"),
            UserPantry(user_id=demo_user.id, ingredient="tomatoes", quantity=1.0, unit="kg"),
            UserPantry(user_id=demo_user.id, ingredient="onions", quantity=0.5, unit="kg"),
            UserPantry(user_id=demo_user.id, ingredient="garlic", quantity=0.2, unit="kg"),
            UserPantry(user_id=demo_user.id, ingredient="olive oil", quantity=0.5, unit="l"),
            UserPantry(user_id=demo_user.id, ingredient="eggs", quantity=12.0, unit="pieces"),
            UserPantry(user_id=demo_user.id, ingredient="milk", quantity=2.0, unit="l"),
            UserPantry(user_id=demo_user.id, ingredient="bread", quantity=1.0, unit="loaf"),
            UserPantry(user_id=demo_user.id, ingredient="cheese", quantity=0.5, unit="kg"),
            UserPantry(user_id=demo_user.id, ingredient="lettuce", quantity=0.3, unit="kg"),
            UserPantry(user_id=demo_user.id, ingredient="carrots", quantity=0.5, unit="kg"),
            UserPantry(user_id=demo_user.id, ingredient="potatoes", quantity=2.0, unit="kg"),
            UserPantry(user_id=demo_user.id, ingredient="salt", quantity=1.0, unit="kg"),
            UserPantry(user_id=demo_user.id, ingredient="pepper", quantity=0.1, unit="kg"),
        ]

        db.add_all(demo_pantry_items)
        db.commit()

        logger.info(f"✅ {len(demo_pantry_items)} pantry items created")

        logger.info("\n" + "=" * 60)
        logger.info("✅ DEMO USER CREATED SUCCESSFULLY!")
        logger.info("=" * 60)
        logger.info("\n📝 Login Credentials:")
        logger.info("  Email:    demo@cookingapp.com")
        logger.info("  Password: demo123")
        logger.info("\n📊 Profile:")
        logger.info(f"  Age: {demo_profile.age}")
        logger.info(f"  Diet: {demo_profile.diet_type}")
        logger.info(f"  Breakfast target: {demo_profile.breakfast_calories} cal")
        logger.info(f"  Lunch target: {demo_profile.lunch_calories} cal")
        logger.info(f"  Dinner target: {demo_profile.dinner_calories} cal")
        logger.info(f"\n🥘 Pantry: {len(demo_pantry_items)} items")

        logger.info("\n📌 Next steps:")
        logger.info("  1. Start API: uvicorn api.main:app --reload")
        logger.info("  2. Test API: http://localhost:8000/docs")
        logger.info("  3. Login with demo@cookingapp.com / demo123")

    except Exception as e:
        logger.error(f"\n❌ Demo user creation failed: {e}")
        db.rollback()
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    create_demo_user()
