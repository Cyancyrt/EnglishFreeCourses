"""Bound request bodies at ASGI level, independently of claimed Content-Length."""
from starlette.responses import JSONResponse

class BoundedBodyMiddleware:
    def __init__(self, app, limit=32768):
        self.app, self.limit = app, limit

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http' or scope['method'] in ('GET','HEAD','OPTIONS'):
            return await self.app(scope, receive, send)
        chunks = bytearray()
        while True:
            message = await receive()
            if message['type'] == 'http.disconnect':
                return
            chunks.extend(message.get('body', b''))
            if len(chunks) > self.limit:
                return await JSONResponse({'detail':'Request too large'},413)(scope,receive,send)
            if not message.get('more_body',False):
                break
        sent = False
        async def replay():
            nonlocal sent
            if not sent:
                sent = True
                return {'type':'http.request','body':bytes(chunks),'more_body':False}
            return await receive()
        return await self.app(scope,replay,send)
