import requests, re, threading
from queue import Queue

q = Queue()
lock = threading.Lock()
working_proxies = []
threads =[]
counter = 0

regex = r"[0-9]+(?:\.[0-9]+){3}:[0-9]+"
c = requests.get("https://api.proxyscrape.com/v4/free-proxy-list/get?request=display_proxies&proxy_format=protocolipport&format=text")
test_str = c.text
a = re.finditer(regex, test_str, re.MULTILINE)
for i in a:
    q.put(i.group())
print(q.qsize())

def check_proxies():
    global q
    while not q.empty():
        proxy = q.get()
        try:
            res=requests.get("http://httpbin.org/ip",proxies={"http":proxy,"https":proxy}, timeout=10)
        except Exception as e:
            print(f"Failed with {proxy}: {e}")
            continue
        finally:
            q.task_done()
        if res.status_code== 200:
            print(proxy)
            with lock:
                working_proxies.append(proxy)

for _ in range(50):
    t= threading.Thread(target=check_proxies)
    t.start()
    threads.append(t)
for t in threads:
    t.join()

working_proxies = list(set(working_proxies))
print(len(working_proxies))
def proxy_rotation(site):
    global counter
    try:
        res = requests.get(site,proxies={
            "http":working_proxies[counter],
            "https":working_proxies[counter]
        })
    except Exception as e:
        print(f"Failed with {working_proxies[counter]}: {e}")
    finally:
        counter+=1
        counter = counter % len(working_proxies)























