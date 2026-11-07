from app import db
from datetime import datetime

class WasteCategory(db.Model):
    __tablename__ = 'waste_categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    display_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    color_code = db.Column(db.String(10))
    icon = db.Column(db.String(50))
    is_recyclable = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    guides = db.relationship('RecyclingGuide', backref='category', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'display_name': self.display_name,
            'description': self.description,
            'color_code': self.color_code,
            'icon': self.icon,
            'is_recyclable': self.is_recyclable
        }

class RecyclingGuide(db.Model):
    __tablename__ = 'recycling_guides'
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('waste_categories.id'))
    material_type = db.Column(db.String(100))
    is_recyclable = db.Column(db.Boolean, default=True)
    preparation_steps = db.Column(db.JSON)
    what_to_avoid = db.Column(db.JSON)
    where_to_recycle = db.Column(db.Text)
    recycled_products = db.Column(db.JSON)
    environmental_benefits = db.Column(db.Text)
    items_included = db.Column(db.JSON)
    can_recycle = db.Column(db.JSON)
    cannot_recycle = db.Column(db.JSON)
    common_mistakes = db.Column(db.JSON)
    disposal_locations = db.Column(db.JSON)
    region_notes = db.Column(db.JSON)
    sources = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, region=None):
        data = {
            'id': self.id,
            'material_type': self.material_type,
            'is_recyclable': self.is_recyclable,
            'preparation_steps': self.preparation_steps,
            'what_to_avoid': self.what_to_avoid,
            'where_to_recycle': self.where_to_recycle,
            'recycled_products': self.recycled_products,
            'environmental_benefits': self.environmental_benefits,
            'items_included': self.items_included,
            'can_recycle': self.can_recycle,
            'cannot_recycle': self.cannot_recycle,
            'common_mistakes': self.common_mistakes,
            'disposal_locations': self.disposal_locations,
            'region_notes': self.region_notes,
            'sources': self.sources,
            'category': self.category.to_dict() if self.category else None
        }
        if region:
            notes = self.region_notes or {}
            data['local_notes'] = notes.get(region) or notes.get('general')
            data['region'] = region if notes.get(region) else 'general'
        return data
