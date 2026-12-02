import json, sys, urllib.request
URL = sys.argv[1]
def post(obj, sid=None):
    h={'Content-Type':'application/json','Accept':'application/json, text/event-stream'}
    if sid: h['Mcp-Session-Id']=sid
    req=urllib.request.Request(URL, data=json.dumps(obj).encode(), method='POST', headers=h)
    with urllib.request.urlopen(req, timeout=20) as r:
        body=r.read().decode('utf-8','replace'); sid2=r.headers.get('Mcp-Session-Id')
    msgs=[]
    for line in body.splitlines():
        if line.startswith('data:'): msgs.append(json.loads(line[5:]))
    if not msgs and body.strip().startswith('{'): msgs=[json.loads(body)]
    return sid2, msgs
sid, m = post({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"fio","version":"1"}}})
print('server', m[0]['result'].get('serverInfo'))
post({"jsonrpc":"2.0","method":"notifications/initialized"}, sid)
_, m = post({"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}, sid)
tools = m[0]['result']['tools']; print('tools', len(tools))
for t in tools: print('-', t['name'], '|', (t.get('description') or '').replace('\n',' ')[:110])
if len(sys.argv) > 2:
    _, m = post({"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":sys.argv[2],"arguments":json.loads(sys.argv[3]) if len(sys.argv)>3 else {}}}, sid)
    print(json.dumps(m[0], ensure_ascii=False)[:1500])
