"""Delete a user and every row that depends on them, children first, so MySQL foreign keys never block it.

Walks the SQLAlchemy metadata instead of hardcoding tables, so new feature tables are covered automatically.
Uploaded files (analysed images, avatar) are removed from disk too.
"""
import os
from flask import current_app
from sqlalchemy import select, delete
from app import db


def _dependents(table):
    """(child_table, fk_column, parent_column) for every FK pointing at `table`."""
    out = []
    for child in db.metadata.sorted_tables:
        for fk in child.foreign_keys:
            if fk.column.table is table and child is not table:
                out.append((child, fk.parent, fk.column))
    return out


def _purge(table, column, values, seen):
    if not values:
        return
    for child, fk_col, parent_col in _dependents(table):
        parent_vals = db.session.execute(select(parent_col).where(column.in_(values))).scalars().all() if parent_col is not column else values
        child_pk = list(child.primary_key.columns)[0]
        child_ids = db.session.execute(select(child_pk).where(fk_col.in_(parent_vals))).scalars().all()
        key = (child.name, tuple(sorted(child_ids)))
        if child_ids and key not in seen:
            seen.add(key)
            _purge(child, child_pk, child_ids, seen)
            db.session.execute(delete(child).where(child_pk.in_(child_ids)))


def _remove_files(user_id):
    from app.models.prediction import Prediction
    paths = [p.image_path for p in Prediction.query.filter_by(user_id=user_id).all() if p.image_path]
    paths.append(os.path.join(current_app.config['UPLOAD_FOLDER'], 'avatars', f'{user_id}.png'))
    for path in paths:
        try:
            if os.path.isfile(path):
                os.remove(path)
        except OSError:
            pass


def delete_user(user_id):
    users = db.metadata.tables['users']
    _remove_files(user_id)
    _purge(users, users.c.id, [user_id], set())
    centres = db.metadata.tables['recycling_centres']  # suggestions link by data_source text, not FK; unverified ones die with the account
    pending = db.session.execute(select(centres.c.id).where(centres.c.data_source == f'user_suggestion:{user_id}', centres.c.is_verified.is_(False))).scalars().all()
    _purge(centres, centres.c.id, pending, set())
    db.session.execute(delete(centres).where(centres.c.id.in_(pending)))
    db.session.execute(delete(users).where(users.c.id == user_id))
    db.session.commit()
