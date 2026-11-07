from app import db
from datetime import datetime

class RecyclingCentre(db.Model):
    __tablename__ = 'recycling_centres'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    address = db.Column(db.String(500))
    city = db.Column(db.String(100))
    country = db.Column(db.String(100), default='Australia')
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    website = db.Column(db.String(255))
    opening_hours = db.Column(db.JSON)
    is_verified = db.Column(db.Boolean, default=False)
    verification_date = db.Column(db.DateTime)
    data_source = db.Column(db.String(100))
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    materials = db.relationship('CentreMaterial', backref='centre', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'address': self.address,
            'city': self.city,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'phone': self.phone,
            'website': self.website,
            'opening_hours': self.opening_hours,
            'is_verified': self.is_verified,
            'data_source': self.data_source,
            'last_updated': self.last_updated.isoformat() if self.last_updated else None,
            'materials': [m.to_dict() for m in self.materials]
        }

class CentreMaterial(db.Model):
    __tablename__ = 'centre_materials'
    id = db.Column(db.Integer, primary_key=True)
    centre_id = db.Column(db.Integer, db.ForeignKey('recycling_centres.id'))
    material_name = db.Column(db.String(100))

    def to_dict(self):
        return {'id': self.id, 'material_name': self.material_name}
