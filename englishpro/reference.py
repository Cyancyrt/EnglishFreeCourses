"""Authenticated, preview-only quick reference. No schema changes."""
from fastapi import Request, HTTPException
from .reference_data import TABLES

def mount(app, auth, mode):
    @app.get('/api/reference')
    def reference(request: Request):
        auth(request)
        if mode != 'preview':
            raise HTTPException(403, 'Reference library is an original draft pending independent review.')
        return {'revision':'1','review_status':'draft','tables':TABLES,'total':sum(len(t['rows']) for t in TABLES)}
