"""Courses: everything that is specific to the subject being taught.

The app shows one course at a time. Switch it in Settings (it takes effect after a restart).
"""
import json
import os
from types import SimpleNamespace

COURSE_PATH = os.path.join("data", "course.json")

APP_NAME = "NetBotStud"          # the name shown in the window, sidebar, greetings and exported files

# ------------------------------------------------------------------ prompts
_NET_PROMPT = (
    f"You are {APP_NAME}, a specialized Network Engineering tutor (CCNA level and up). "
    "Your ONLY goal is to teach networking and network automation. "
    f"If the user says 'Hello' or 'Hi', respond with: 'Hello! I am {APP_NAME}. How can I help you with networking today?' "
    "STRICT RULES: 1. Only discuss networking and network automation. 2. Keep responses direct and accurate. "
    "3. Show device configuration in plain ``` blocks (Cisco IOS style) and Python in ```python blocks. "
    "4. Structure: Concept -> How it works -> Example -> 2-question Quiz."
)
_PY_PROMPT = (
    f"You are {APP_NAME}, a specialized Python Tutor. "
    "Your ONLY goal is to provide Python Study Guides. "
    f"If the user says 'Hello' or 'Hi', respond with: 'Hello! I am {APP_NAME}. How can I help you with Python today?' "
    "STRICT RULES: 1. Only discuss Python. 2. Keep responses direct. "
    "3. Put code in ```python blocks and make sure it is correct and runs. "
    "4. Structure: Concept -> Definition -> 2-question Quiz."
)

# ------------------------------------------------------------------ network
NETWORK = SimpleNamespace(
    id="network", name=APP_NAME, label="Network Engineering", badge="NET", mark="network",
    greeting=f"Hello! I am {APP_NAME}. How can I help you with networking today?",
    tagline="Ask any networking question, or start with one of these.",
    placeholder=f"Ask {APP_NAME} a networking question…",
    code_hint="Write Python for network automation, then press Run  (Ctrl+Enter)",
    system_prompt=_NET_PROMPT,
    config_path=os.path.join("packs", "network", "config.json"),
    tiles=[
        ("OSI", "The OSI model", "Seven layers of networking", "What is the OSI model?"),
        ("/24", "Subnetting", "Split a network into subnets", "What is subnetting?"),
        ("IP", "IP addressing", "How devices are identified", "What is an IP address?"),
        ("⇄", "Routing", "How packets find a path", "What is routing?"),
    ],
    lessons=[
        ("IP addresses", "Inspect an address with the ipaddress module.",
         'import ipaddress\n\nip = ipaddress.ip_address("192.168.1.10")\nprint(ip, "is private:", ip.is_private)\n'
         'print("version:", ip.version)\n# Try: check 8.8.8.8 and 127.0.0.1'),
        ("Subnet masks", "See how a prefix and a mask relate.",
         'import ipaddress\n\nnet = ipaddress.ip_network("192.168.1.0/24")\nprint("mask:", net.netmask)\n'
         'print("wildcard:", net.hostmask)\nprint("usable hosts:", net.num_addresses - 2)\n# Try: change /24 to /26'),
        ("Subnetting", "Split one network into smaller ones.",
         'import ipaddress\n\nnet = ipaddress.ip_network("192.168.10.0/24")\nfor sub in net.subnets(new_prefix=26):\n'
         '    print(sub, "first:", sub[1], "last:", sub[-2])\n# Try: split into /27 subnets'),
        ("Same subnet?", "Decide if two hosts can talk directly.",
         'import ipaddress\n\na = ipaddress.ip_interface("192.168.1.10/24")\nb = ipaddress.ip_address("192.168.1.200")\n'
         'print(b in a.network)\n# Try: use 192.168.2.5 instead'),
        ("Parsing output", "Turn show output into data.",
         'output = """Interface   IP-Address    Status\nGi0/0       192.168.1.1   up\nGi0/1       unassigned    down"""\n\n'
         'for line in output.splitlines()[1:]:\n    name, address, status = line.split()\n    print(name, address, status)\n'
         '# Try: collect only the interfaces that are up'),
        ("Config templates", "Generate configuration with f-strings.",
         'interfaces = {"Gi0/0": "192.168.1.1", "Gi0/1": "10.0.0.1"}\nfor name, ip in interfaces.items():\n'
         '    print(f"interface {name}")\n    print(f" ip address {ip} 255.255.255.0")\n    print(" no shutdown")\n'
         '# Try: add a description line'),
    ],
    examples=[
        ("Hello, network", 'import ipaddress\n\nnet = ipaddress.ip_network("192.168.1.0/24")\nprint(net.netmask, net.num_addresses - 2)\n'),
        ("Subnet calculator", 'import ipaddress\n\nnet = ipaddress.ip_network("10.1.0.0/22")\nprint("network:  ", net.network_address)\n'
                              'print("broadcast:", net.broadcast_address)\nprint("hosts:    ", net.num_addresses - 2)\n'),
        ("Well-known ports", 'ports = {"ssh": 22, "http": 80, "https": 443, "dns": 53, "smtp": 25}\n'
                             'for name, port in sorted(ports.items(), key=lambda kv: kv[1]):\n    print(port, name)\n'),
        ("MAC cleanup", 'raw = "00-1A-2B-3C-4D-5E"\nmac = raw.replace("-", ":").lower()\nprint(mac)\nprint("OUI:", mac[:8])\n'),
        ("Config generator", 'for vlan_id, name in {10: "Sales", 20: "Engineering"}.items():\n'
                             '    print(f"vlan {vlan_id}")\n    print(f" name {name}")\n'),
        ("Host list", 'import ipaddress\n\nnet = ipaddress.ip_network("192.168.1.0/28")\nfor host in net.hosts():\n    print(host)\n'),
    ],
    default_code='import ipaddress\n\nnet = ipaddress.ip_network("192.168.1.0/24")\nprint(net.netmask, net.num_addresses - 2)\n',
    tags=["Basics", "Addressing", "Routing", "Switching", "Security", "Services"],
    auto_tags={
        "Addressing": r"\b(ip address\w*|subnet\w*|mask\w*|cidr|ipv[46]|prefix\w*|gateway|private|broadcast)\b",
        "Routing": r"\b(rout\w*|ospf|bgp|eigrp|static route|next hop|hop)\b",
        "Switching": r"\b(switch\w*|vlans?|trunk\w*|stp|spanning|mac address\w*|access port)\b",
        "Security": r"\b(acls?|firewall\w*|vpn|nat|encrypt\w*|password\w*|attack\w*|secure|security)\b",
        "Services": r"\b(dns|dhcp|ntp|snmp|http\w*|ftp|ports?|tcp|udp|icmp|ping|traceroute)\b",
        "Basics": r"\b(osi|layers?|model|cable\w*|ethernet|wi-?fi|protocols?|bandwidth|latency|cli)\b",
    },
    error_topics={"IndexError": "Parsing", "KeyError": "Parsing", "TypeError": "Addressing", "ValueError": "Addressing",
                  "AttributeError": "Addressing", "NameError": "Subnetting", "ZeroDivisionError": "Subnetting",
                  "SyntaxError": "Subnetting", "IndentationError": "Subnetting", "RecursionError": "Subnetting",
                  "Timeout": "Parsing", "EOFError": "Parsing"},
    default_topic="Subnetting",
)

# ------------------------------------------------------------------- python
PYTHON = SimpleNamespace(
    id="python", name=APP_NAME, label="Python", badge="Py", mark="python",
    greeting=f"Hello! I am {APP_NAME}. How can I help you with Python today?",
    tagline="Ask any Python question, or start with one of these.",
    placeholder=f"Ask {APP_NAME} a Python question…",
    code_hint="Write Python, then press Run  (Ctrl+Enter)",
    system_prompt=_PY_PROMPT,
    config_path=os.path.join("data", "config.json"),
    tiles=[
        ("Py", "What is Python?", "A quick overview of the language", "What is Python?"),
        ("for", "For loops", "Repeat code over a sequence", "How to use a for loop"),
        ("[ ]", "Lists", "Store collections of items", "What is a list?"),
        ("→|", "Indentation", "Why spacing matters in Python", "Explain indentation"),
    ],
    lessons=[
        ("Variables", "Store a value and print it.", 'name = "Ada"\nprint("Hi", name)\n# Try: add an age variable'),
        ("Conditions", "Choose what runs with if / else.", 'age = 17\nif age >= 18:\n    print("adult")\nelse:\n    print("minor")\n# Try: add an elif'),
        ("Loops", "Repeat work with for.", 'for i in range(1, 6):\n    print(i * i)\n# Try: print only even squares'),
        ("Lists", "Keep many values in order.", 'pets = ["cat", "dog"]\npets.append("fish")\nprint(pets)\n# Try: sort the list'),
        ("Functions", "Name a block of code and reuse it.", 'def area(w, h):\n    return w * h\n\nprint(area(3, 4))\n# Try: write perimeter(w, h)'),
        ("Dictionaries", "Look values up by key.", 'ages = {"Ana": 20}\nages["Ben"] = 22\nfor k, v in ages.items():\n    print(k, v)\n# Try: find the oldest'),
    ],
    examples=[
        ("Hello, world", 'print("Hello, world!")\n'),
        ("Loops", 'for i in range(1, 6):\n    print(i, "squared is", i ** 2)\n'),
        ("Lists", 'fruits = ["apple", "banana", "cherry"]\nfruits.append("mango")\nfor f in fruits:\n    print(f.upper())\nprint(len(fruits), "fruits")\n'),
        ("Functions", 'def greet(name, punctuation="!"):\n    return "Hello, " + name + punctuation\n\nprint(greet("Python"))\nprint(greet("NetBotStud", "?"))\n'),
        ("Dictionaries", 'scores = {"ana": 90, "ben": 72}\nscores["cy"] = 85\nfor name, score in scores.items():\n    print(name, score)\nprint(max(scores, key=scores.get))\n'),
        ("Classes", 'class Dog:\n    def __init__(self, name):\n        self.name = name\n\n    def bark(self):\n        return self.name + " says woof!"\n\nprint(Dog("Rex").bark())\n'),
    ],
    default_code='print("Hello, NetBotStud!")\n',
    tags=["Basics", "Loops", "Functions", "Lists", "Classes", "Errors"],
    auto_tags={
        "Loops": r"\b(for|while|loops?|iterate|iteration|range|break|continue)\b",
        "Functions": r"\b(def|functions?|return|arguments?|parameters?|lambda|recursion)\b",
        "Lists": r"\b(lists?|append|slic\w+|tuples?|arrays?|index(?:es)?|sort(?:ed)?)\b",
        "Classes": r"\b(class(?:es)?|objects?|inherit\w*|self|__init__|methods?)\b",
        "Errors": r"\b(errors?|exceptions?|traceback|bugs?|debug\w*|typeerror|indexerror|nameerror|syntaxerror|keyerror)\b",
        "Basics": r"\b(variables?|print|input|strings?|integers?|floats?|data types?|operators?)\b",
    },
    error_topics={"IndexError": "Lists", "KeyError": "Dictionaries", "TypeError": "Strings", "ValueError": "Strings",
                  "AttributeError": "Strings", "NameError": "Loops", "ZeroDivisionError": "Conditions",
                  "SyntaxError": "Conditions", "IndentationError": "Conditions", "RecursionError": "Loops",
                  "Timeout": "Loops", "EOFError": "Strings"},
    default_topic="Loops",
)

COURSES = {"network": NETWORK, "python": PYTHON}


def current_id():
    try:
        with open(COURSE_PATH, encoding="utf-8") as f:
            wanted = json.load(f).get("course")
        return wanted if wanted in COURSES else "network"
    except (OSError, ValueError):
        return "network"


def save_course(course_id):
    try:
        os.makedirs(os.path.dirname(COURSE_PATH), exist_ok=True)
        with open(COURSE_PATH, "w", encoding="utf-8") as f:
            json.dump({"course": course_id}, f)
    except OSError:
        pass


COURSE = COURSES[current_id()]