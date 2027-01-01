"""Network Engineering practice: Python challenges, CLI labs and the subnet drill."""
from app.netlab import _short

TOPICS = ["Router basics", "Subnetting", "Addressing", "Parsing", "Routing", "Switching", "Security"]


def _code(key, topic, title, signature, task, tests, *hints):
    return {"key": key, "kind": "code", "topic": topic, "title": title, "signature": signature, "task": task,
            "tests": tests, "hints": hints}


def _lab(key, topic, title, task, device, interfaces, checks, *hints):
    return {"key": key, "kind": "cli", "topic": topic, "title": title, "signature": "", "task": task,
            "tests": checks, "hints": hints, "device": device, "interfaces": interfaces, "checks": checks}


_BLANK = {"ip": None, "mask": None, "desc": "", "shut": True, "vlan": 1, "swmode": None, "acl": None}


def _i(device, name):
    """An interface's settings, or blanks if it doesn't exist yet."""
    return device.ifaces.get(name) or _BLANK


# ---- checks used by the labs: (description, expected text, test(device) -> (ok, what was found))
def hostname(v):
    return (f"Hostname is {v}", repr(v), lambda d: (d.hostname == v, repr(d.hostname)))


def addr(iface, ip, mask):
    return (f"{_short(iface)} has {ip} {mask}", f"{ip} {mask}",
            lambda d: (_i(d, iface)["ip"] == ip and _i(d, iface)["mask"] == mask,
                       f"{_i(d, iface)['ip']} {_i(d, iface)['mask']}"))


def is_up(iface):
    return (f"{_short(iface)} is enabled (no shutdown)", "up",
            lambda d: (not _i(d, iface)["shut"], "shutdown" if _i(d, iface)["shut"] else "up"))


def desc(iface, text):
    return (f"{_short(iface)} description is {text}", repr(text),
            lambda d: (_i(d, iface)["desc"] == text, repr(_i(d, iface)["desc"])))


def route(net, mask, hop):
    return (f"Static route {net} {mask} via {hop}", "present",
            lambda d: ((net, mask, hop) in d.routes, "missing" if (net, mask, hop) not in d.routes else "present"))


def saved():
    return ("Configuration saved to startup-config", "saved", lambda d: (d.saved, "saved" if d.saved else "not saved"))


def secret():
    return ("Enable secret is set", "set", lambda d: (bool(d.secret), "set" if d.secret else "missing"))


def vlan(vid, name):
    return (f"VLAN {vid} is named {name}", repr(name), lambda d: (d.vlans.get(vid) == name, repr(d.vlans.get(vid))))


def access(iface, vid):
    return (f"{_short(iface)} is an access port in VLAN {vid}", f"access, VLAN {vid}",
            lambda d: (_i(d, iface)["vlan"] == vid and _i(d, iface)["swmode"] == "access",
                       f"{_i(d, iface)['swmode']}, VLAN {_i(d, iface)['vlan']}"))


def gateway(ip):
    return (f"Default gateway is {ip}", repr(ip), lambda d: (d.gateway == ip, repr(d.gateway)))


def console():
    return ("Console password is cisco and login is on", "cisco, login",
            lambda d: (d.console["password"] == "cisco" and d.console["login"],
                       f"{d.console['password']}, {'login' if d.console['login'] else 'no login'}"))


def encryption():
    return ("Password encryption is on", "on", lambda d: (d.pw_enc, "on" if d.pw_enc else "off"))


def ospf_net(pid, ip, wild, area):
    return (f"OSPF {pid} advertises {ip} {wild} in area {area}", "present",
            lambda d: ((ip, wild, area) in d.ospf.get(pid, {}).get("networks", []), "missing"
                       if (ip, wild, area) not in d.ospf.get(pid, {}).get("networks", []) else "present"))


def ospf_id(pid, rid):
    return (f"OSPF {pid} router-id is {rid}", repr(rid), lambda d: (d.ospf.get(pid, {}).get("id") == rid,
                                                                    repr(d.ospf.get(pid, {}).get("id"))))


def acl_rule(num, action, src):
    return (f"ACL {num}: {action} {src}", "present",
            lambda d: ((action, src) in d.acls.get(num, []), "missing" if (action, src) not in d.acls.get(num, [])
                       else "present"))


def acl_on(iface, num, direction):
    return (f"{_short(iface)} uses ACL {num} {direction}", f"{num} {direction}",
            lambda d: (_i(d, iface)["acl"] == (str(num), direction), str(_i(d, iface)["acl"])))


G0, G1 = "GigabitEthernet0/0", "GigabitEthernet0/1"
F1, F2 = "FastEthernet0/1", "FastEthernet0/2"

_SAMPLE_A = ("Interface IP-Address OK? Method Status Protocol\\nGi0/0 192.168.1.1 YES manual up up\\n"
             "Gi0/1 unassigned YES unset administratively down down")
_SAMPLE_B = ("Interface IP-Address OK? Method Status Protocol\\nGi0/0 10.0.0.1 YES manual up up\\n"
             "Lo0 1.1.1.1 YES manual up up\\nGi0/2 10.9.9.9 YES manual down down")

BY_KEY = {
    "lab_name": _lab(
        "lab_name", "Router basics", "Name and secure a router",
        "Name the router R1, set the enable secret to cisco123, and save the configuration.",
        "router", [G0, G1], [hostname("R1"), secret(), saved()],
        "You need privileged EXEC (enable) before configure terminal.",
        "enable secret <password> is a global configuration command. Save with copy running-config startup-config."),
    "lab_iface": _lab(
        "lab_iface", "Router basics", "Bring up an interface",
        "On GigabitEthernet0/0 set the address 192.168.1.1 with mask 255.255.255.0, add the description LAN, "
        "and enable the interface.",
        "router", [G0, G1],
        [addr(G0, "192.168.1.1", "255.255.255.0"), desc(G0, "LAN"), is_up(G0)],
        "Router interfaces start shut down. Use no shutdown.", "Enter the interface with: interface g0/0"),
    "drill": {"key": "drill", "kind": "drill", "topic": "Subnetting", "title": "Subnet drill", "signature": "",
              "task": "Answer random subnetting questions. Get 10 right in a row to master it.", "tests": [],
              "hints": ()},
    "usable_hosts": _code(
        "usable_hosts", "Subnetting", "Usable hosts", "usable_hosts(prefix)",
        "Return how many usable host addresses a subnet with this prefix length has.",
        [("usable_hosts(24)", 254), ("usable_hosts(26)", 62), ("usable_hosts(30)", 2), ("usable_hosts(16)", 65534)],
        "There are 32 - prefix host bits.", "Take 2 ** host_bits, then subtract the network and broadcast addresses."),
    "mask_to_prefix": _code(
        "mask_to_prefix", "Subnetting", "Mask to prefix", "mask_to_prefix(mask)",
        "Turn a dotted mask like 255.255.255.0 into a prefix length like 24.",
        [("mask_to_prefix('255.255.255.0')", 24), ("mask_to_prefix('255.255.255.192')", 26),
         ("mask_to_prefix('255.0.0.0')", 8)],
        "The prefix length is the number of 1 bits in the mask.", "bin(192) is '0b11000000'. Count the '1' characters."),
    "network_address": _code(
        "network_address", "Subnetting", "Network address", "network_address(ip, prefix)",
        "Return the network address of an IP and prefix, as text.",
        [("network_address('192.168.1.77', 24)", "192.168.1.0"), ("network_address('10.5.130.9', 17)", "10.5.128.0"),
         ("network_address('172.16.5.200', 26)", "172.16.5.192")],
        "import ipaddress. ip_network(..., strict=False) accepts an address with host bits set.",
        "str(network.network_address) gives the text."),
    "same_subnet": _code(
        "same_subnet", "Subnetting", "Same subnet?", "same_subnet(ip1, ip2, prefix)",
        "Return True if both addresses are in the same subnet for this prefix length.",
        [("same_subnet('192.168.1.10', '192.168.1.200', 24)", True),
         ("same_subnet('192.168.1.10', '192.168.2.10', 24)", False),
         ("same_subnet('10.0.0.1', '10.0.3.1', 22)", True), ("same_subnet('10.0.0.1', '10.0.4.1', 22)", False)],
        "Compare the network address of each one.", "ip_network(f'{ip}/{prefix}', strict=False) builds the network."),
    "is_private": _code(
        "is_private", "Addressing", "Private address?", "is_private(ip)",
        "Return True if the IPv4 address is in a private (RFC 1918) range.",
        [("is_private('10.1.2.3')", True), ("is_private('172.16.0.1')", True), ("is_private('172.32.0.1')", False),
         ("is_private('192.168.5.5')", True), ("is_private('8.8.8.8')", False)],
        "The ranges are 10.0.0.0/8, 172.16.0.0/12 and 192.168.0.0/16.",
        "With ipaddress you can test: address in network."),
    "lab_links": _lab(
        "lab_links", "Router basics", "Links and a loopback",
        "Configure Gi0/0 as 10.0.0.1 255.255.255.252, Gi0/1 as 10.0.0.5 255.255.255.252, both enabled, and "
        "Loopback0 as 1.1.1.1 255.255.255.255.",
        "router", [G0, G1],
        [addr(G0, "10.0.0.1", "255.255.255.252"), addr(G1, "10.0.0.5", "255.255.255.252"), is_up(G0), is_up(G1),
         addr("Loopback0", "1.1.1.1", "255.255.255.255")],
        "interface loopback 0 creates the loopback.", "Loopbacks are up by default, but the two Gi ports need no shutdown."),
    "lab_static": _lab(
        "lab_static", "Routing", "Static routes",
        "Enable Gi0/0 with 192.168.1.1 255.255.255.0. Add a route to 10.10.0.0 255.255.0.0 via 192.168.1.2 and a "
        "default route (0.0.0.0 0.0.0.0) via 192.168.1.254.",
        "router", [G0, G1],
        [addr(G0, "192.168.1.1", "255.255.255.0"), is_up(G0), route("10.10.0.0", "255.255.0.0", "192.168.1.2"),
         route("0.0.0.0", "0.0.0.0", "192.168.1.254")],
        "The format is: ip route <network> <mask> <next-hop>.", "A default route uses 0.0.0.0 for both network and mask."),
    "lab_vlans": _lab(
        "lab_vlans", "Switching", "VLANs on a switch",
        "Create VLAN 10 named Sales and VLAN 20 named Engineering. Make Fa0/1 an access port in VLAN 10 and "
        "Fa0/2 an access port in VLAN 20.",
        "switch", [F1, F2],
        [vlan(10, "Sales"), vlan(20, "Engineering"), access(F1, 10), access(F2, 20)],
        "vlan 10 enters VLAN configuration mode, where name works.",
        "On the port: switchport mode access, then switchport access vlan 10."),
    "lab_switch": _lab(
        "lab_switch", "Switching", "Switch management",
        "Name the switch SW1, give VLAN 1 the address 192.168.1.10 255.255.255.0 and enable it, and set the "
        "default gateway to 192.168.1.1.",
        "switch", [F1, F2],
        [hostname("SW1"), addr("Vlan1", "192.168.1.10", "255.255.255.0"), is_up("Vlan1"), gateway("192.168.1.1")],
        "The management address goes on the SVI: interface vlan 1.",
        "A switch uses ip default-gateway, not a default route."),
    "parse_brief": _code(
        "parse_brief", "Parsing", "Parse show output", "parse_brief(text)",
        "Read the output of 'show ip interface brief' and return a dict of interface name to IP address, only for "
        "interfaces whose Status is up. Skip the header line.",
        [(f"parse_brief('{_SAMPLE_A}')".replace("\\n", "\\n"), None), (f"parse_brief('{_SAMPLE_B}')", None)],
        "text.splitlines()[1:] skips the header. split() breaks a line into columns.",
        "Status is the 5th column (index 4). 'administratively down' has two words, but its 5th column is not up."),
    "lab_console": _lab(
        "lab_console", "Security", "Console password",
        "Set the console password to cisco, require login on the console line, and turn on password encryption.",
        "router", [G0, G1], [console(), encryption()],
        "line console 0 enters line configuration mode. Then password and login.",
        "service password-encryption is a global command."),
    "lab_acl": _lab(
        "lab_acl", "Security", "Standard ACL",
        "Create standard ACL 10 that permits 192.168.1.0 with wildcard 0.0.0.255, then apply it inbound on Gi0/1.",
        "router", [G0, G1],
        [acl_rule(10, "permit", "192.168.1.0 0.0.0.255"), acl_on(G1, 10, "in")],
        "access-list 10 permit 192.168.1.0 0.0.0.255 is a global command.",
        "Apply it on the interface with ip access-group 10 in. Everything not permitted is denied by default."),
    "lab_ospf": _lab(
        "lab_ospf", "Routing", "OSPF basics",
        "Enable Gi0/0 with 192.168.1.1 255.255.255.0. Start OSPF process 1, set router-id 1.1.1.1 and advertise "
        "192.168.1.0 with wildcard 0.0.0.255 in area 0.",
        "router", [G0, G1],
        [addr(G0, "192.168.1.1", "255.255.255.0"), is_up(G0), ospf_id(1, "1.1.1.1"),
         ospf_net(1, "192.168.1.0", "0.0.0.255", 0)],
        "router ospf 1 enters router configuration mode.",
        "network <address> <wildcard> area <n>. A wildcard mask is the inverse of the subnet mask."),
}

_ORDER = ["lab_name", "lab_iface", "drill", "usable_hosts", "mask_to_prefix", "network_address", "same_subnet",
          "is_private", "lab_links", "lab_static", "lab_vlans", "lab_switch", "parse_brief", "lab_console",
          "lab_acl", "lab_ospf"]

SOLUTIONS = {
    "lab_name": "enable\nconfigure terminal\nhostname R1\nenable secret cisco123\nend\ncopy running-config startup-config\n",
    "lab_iface": "enable\nconfigure terminal\ninterface gigabitethernet0/0\n ip address 192.168.1.1 255.255.255.0\n"
                 " description LAN\n no shutdown\n",
    "drill": "Work out the block size first: 256 minus the interesting octet of the mask. Network addresses are "
             "multiples of the block size.",
    "usable_hosts": "def usable_hosts(prefix):\n    return 2 ** (32 - prefix) - 2\n",
    "mask_to_prefix": 'def mask_to_prefix(mask):\n    return sum(bin(int(octet)).count("1") for octet in mask.split("."))\n',
    "network_address": 'import ipaddress\n\ndef network_address(ip, prefix):\n    net = ipaddress.ip_network(f"{ip}/{prefix}", strict=False)\n    return str(net.network_address)\n',
    "same_subnet": 'import ipaddress\n\ndef same_subnet(ip1, ip2, prefix):\n    net = ipaddress.ip_network(f"{ip1}/{prefix}", strict=False)\n    return ipaddress.ip_address(ip2) in net\n',
    "is_private": 'import ipaddress\n\ndef is_private(ip):\n    address = ipaddress.ip_address(ip)\n    ranges = ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")\n    return any(address in ipaddress.ip_network(r) for r in ranges)\n',
    "lab_links": "enable\nconfigure terminal\ninterface g0/0\n ip address 10.0.0.1 255.255.255.252\n no shutdown\n"
                 "interface g0/1\n ip address 10.0.0.5 255.255.255.252\n no shutdown\ninterface loopback 0\n"
                 " ip address 1.1.1.1 255.255.255.255\n",
    "lab_static": "enable\nconfigure terminal\ninterface g0/0\n ip address 192.168.1.1 255.255.255.0\n no shutdown\n"
                  "exit\nip route 10.10.0.0 255.255.0.0 192.168.1.2\nip route 0.0.0.0 0.0.0.0 192.168.1.254\n",
    "lab_vlans": "enable\nconfigure terminal\nvlan 10\n name Sales\nvlan 20\n name Engineering\ninterface fa0/1\n"
                 " switchport mode access\n switchport access vlan 10\ninterface fa0/2\n switchport mode access\n"
                 " switchport access vlan 20\n",
    "lab_switch": "enable\nconfigure terminal\nhostname SW1\ninterface vlan 1\n ip address 192.168.1.10 255.255.255.0\n"
                  " no shutdown\nexit\nip default-gateway 192.168.1.1\n",
    "parse_brief": 'def parse_brief(text):\n    result = {}\n    for line in text.splitlines()[1:]:\n        parts = line.split()\n'
                   '        if len(parts) >= 5 and parts[4] == "up" and parts[1] != "unassigned":\n'
                   '            result[parts[0]] = parts[1]\n    return result\n',
    "lab_console": "enable\nconfigure terminal\nline console 0\n password cisco\n login\nexit\nservice password-encryption\n",
    "lab_acl": "enable\nconfigure terminal\naccess-list 10 permit 192.168.1.0 0.0.0.255\ninterface g0/1\n"
               " ip access-group 10 in\n",
    "lab_ospf": "enable\nconfigure terminal\ninterface g0/0\n ip address 192.168.1.1 255.255.255.0\n no shutdown\n"
                "router ospf 1\n router-id 1.1.1.1\n network 192.168.1.0 0.0.0.255 area 0\n",
}

# parse_brief tests need real expected values
BY_KEY["parse_brief"]["tests"] = [
    (f"parse_brief('{_SAMPLE_A}')", {"Gi0/0": "192.168.1.1"}),
    (f"parse_brief('{_SAMPLE_B}')", {"Gi0/0": "10.0.0.1", "Lo0": "1.1.1.1"}),
]
CHALLENGES = [BY_KEY[k] for k in _ORDER]