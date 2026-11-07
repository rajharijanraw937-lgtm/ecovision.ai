"""
Run with: python -c "from database.seed_data import seed; seed()"
"""
import sys
sys.path.insert(0, '.')

def seed():
    from app import create_app, db
    from app.models.user import User, UserProfile
    from app.models.waste_category import WasteCategory, RecyclingGuide
    from app.models.quiz import QuizQuestion
    from app.models.environmental import ModelVersion
    from database.guides import ALL_GUIDES, ALL_CATEGORIES

    app = create_app()
    with app.app_context():
        db.create_all()

        if not User.query.filter_by(email='admin@ecovision.ai').first():
            admin = User(email='admin@ecovision.ai', role='admin')
            admin.set_password('Admin@123')
            db.session.add(admin)
            db.session.flush()
            db.session.add(UserProfile(user_id=admin.id, full_name='EcoVision Admin', city='Sydney'))
            db.session.commit()
            print("Admin user created: admin@ecovision.ai / Admin@123")

        for cat_data in ALL_CATEGORIES:
            existing = WasteCategory.query.filter_by(name=cat_data['name']).first()
            if existing:
                for key, value in cat_data.items():
                    if key != 'name':
                        setattr(existing, key, value)
            else:
                db.session.add(WasteCategory(**cat_data))
        db.session.commit()

        for cat_name, guide_data in ALL_GUIDES.items():
            cat = WasteCategory.query.filter_by(name=cat_name).first()
            if not cat:
                continue
            existing_guide = RecyclingGuide.query.filter_by(category_id=cat.id).first()
            if existing_guide:
                for key, value in guide_data.items():
                    setattr(existing_guide, key, value)
            else:
                db.session.add(RecyclingGuide(category_id=cat.id, **guide_data))
        db.session.commit()

        quiz_questions = [
            {'question': 'Which bin should a rinsed aluminium drink can go in?',
             'options': ['Red general waste bin', 'Yellow recycling bin', 'Green organics bin', 'Blue paper bin'],
             'correct_index': 1, 'explanation': 'Rinsed aluminium cans are accepted in the yellow-lid kerbside recycling bin in most Australian councils.',
             'category': 'metal', 'difficulty': 'easy'},
            {'question': 'Can you recycle pizza boxes in the recycling bin?',
             'options': ['Yes, always', 'Only if clean and grease-free', 'Never', 'Only the lid'],
             'correct_index': 1, 'explanation': 'Pizza boxes with heavy grease contamination should go in general waste. Clean sections can sometimes be recycled.',
             'category': 'cardboard', 'difficulty': 'medium'},
            {'question': 'Soft plastics like bread bags belong in:',
             'options': ['Yellow recycling bin', 'Green bin', 'Supermarket soft plastic drop-off', 'Red waste bin'],
             'correct_index': 2, 'explanation': 'Soft plastics tangle recycling machinery. Take them to supermarket soft plastic drop-off points.',
             'category': 'plastic', 'difficulty': 'medium'},
            {'question': 'Which type of glass CANNOT go in kerbside glass recycling?',
             'options': ['Wine bottle', 'Pasta jar', 'Pyrex baking dish', 'Beer bottle'],
             'correct_index': 2, 'explanation': 'Pyrex (borosilicate glass) has a different melting point and contaminates the glass recycling stream.',
             'category': 'glass', 'difficulty': 'hard'},
            {'question': 'What does the recycling number 1 (PET) on plastic mean?',
             'options': ['It has 1 layer of plastic', 'It is a Grade 1 quality plastic', 'It is Polyethylene Terephthalate - commonly recyclable', 'It costs $1 to recycle'],
             'correct_index': 2, 'explanation': 'PET (Polyethylene Terephthalate) is resin identification code 1 and is one of the most widely recycled plastics.',
             'category': 'plastic', 'difficulty': 'hard'},
        ]
        for q_data in quiz_questions:
            if not QuizQuestion.query.filter_by(question=q_data['question']).first():
                db.session.add(QuizQuestion(**q_data))

        if not ModelVersion.query.first():
            db.session.add(ModelVersion(
                version='1.0.0', accuracy=None, dataset_name='Pending - TrashNet or equivalent',
                architecture='MobileNetV2 Transfer Learning', is_active=False,
                model_path='ml/saved_models/waste_classifier.h5'
            ))
        db.session.commit()
        print("Seed data loaded successfully.")

if __name__ == '__main__':
    seed()
