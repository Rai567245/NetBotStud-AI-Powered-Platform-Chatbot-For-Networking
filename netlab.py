"""A small Cisco IOS-style command line, so labs can be practised and checked offline."""
import ipaddress
import re

_IF_NAMES = ["GigabitEthernet", "FastEthernet", "Loopback", "Vlan", "Serial"]
INVALID = "% Invalid input detected."
INCOMPLETE = "% Incomplete command."


def norm_if(text):
    found = re.match(r"^([A-Za-z-]+)\s*(\d[\d/.]*)$", text.strip())
    if not found:
        return None
    word = found.group(1).lower()
    for full in _IF_NAMES:
        if full.lower().startswith(word):
            return full + found.group(2)
    return None


def _ip(text):
    try:
        return str(ipaddress.IPv4Address(text))
    except ValueError:
        return None


def _mask(text):
    try:
        ipaddress.IPv4Network("0.0.0.0/" + text)
        return text if "." in text else None
    except ValueError:
        return None


def _wildcard(text):
    ip = _ip(text)
    if not ip:
        return None
    inverse = str(ipaddress.IPv4Address(int(ipaddress.IPv4Address(ip)) ^ 0xFFFFFFFF))
    return text if _mask(inverse) else None


def _short(name):
    return name.replace("GigabitEthernet", "Gi").replace("FastEthernet", "Fa").replace("Loopback", "Lo")


class Device:
    def __init__(self, kind="router", interfaces=()):
        self.kind = kind
        self.hostname = "Router" if kind == "router" else "Switch"
        self.mode, self.cur = "user", None
        self.ifaces = {}
        for name in interfaces:
            self._add_if(name)
        if kind == "switch":
            self._add_if("Vlan1", shut=True)
        self.vlans = {1: "default"}
        self.routes, self.ospf, self.acls = [], {}, {}
        self.secret = self.gateway = None
        self.console = {"password": None, "login": False}
        self.pw_enc = self.saved = False
        self.cur_vlan = self.cur_ospf = None

    def _add_if(self, name, shut=None):
        self.ifaces[name] = {"ip": None, "mask": None, "desc": "", "vlan": 1, "swmode": None, "acl": None,
                             "shut": (self.kind == "router" and not name.startswith(("Loopback", "Vlan")))
                             if shut is None else shut}

    # ------------------------------------------------------------ prompt
    def prompt(self):
        suffix = {"user": ">", "priv": "#", "config": "(config)#", "if": "(config-if)#", "vlan": "(config-vlan)#",
                  "line": "(config-line)#", "router": "(config-router)#"}[self.mode]
        return self.hostname + suffix

    # ---------------------------------------------------------- commands
    def _tables(self):
        user = [("enable",), ("show", "ip", "interface", "brief"), ("exit",)]
        priv = [("configure", "terminal"), ("show", "running-config"), ("show", "ip", "interface", "brief"),
                ("show", "vlan", "brief"), ("show", "ip", "route"), ("copy", "running-config", "startup-config"),
                ("write", "memory"), ("write",), ("disable",), ("exit",)]
        config = [("hostname", "<name>"), ("interface", "<rest>"), ("ip", "route", "<net>", "<mask>", "<hop>"),
                  ("ip", "default-gateway", "<ip>"), ("vlan", "<id>"), ("enable", "secret", "<pw>"),
                  ("service", "password-encryption"), ("line", "console", "<n>"), ("router", "ospf", "<pid>"),
                  ("access-list", "<num>", "permit|deny", "<rest>"), ("do", "<rest>"), ("exit",), ("end",)]
        sub = {
            "if": [("ip", "address", "<ip>", "<mask>"), ("shutdown",), ("no", "shutdown"), ("description", "<rest>"),
                   ("switchport", "mode", "access|trunk"), ("switchport", "access", "vlan", "<id>"),
                   ("ip", "access-group", "<num>", "in|out"), ("do", "<rest>"), ("exit",), ("end",)],
            "vlan": [("name", "<name>"), ("do", "<rest>"), ("exit",), ("end",)],
            "line": [("password", "<pw>"), ("login",), ("do", "<rest>"), ("exit",), ("end",)],
            "router": [("network", "<ip>", "<wild>", "area", "<n>"), ("router-id", "<ip>"), ("do", "<rest>"),
                       ("exit",), ("end",)],
        }
        return {"user": user, "priv": priv, "config": config, **sub}

    def execute(self, line, _mode=None):
        mode = _mode or self.mode
        orig = line.split()
        low = [w.lower() for w in orig]
        if not low:
            return []
        tables = self._tables()
        tables_to_try = [mode] + (["config"] if mode in ("if", "vlan", "line", "router") else [])
        for table_mode in tables_to_try:
            found = self._match(tables[table_mode], low, orig)
            if found == "incomplete":
                return [INCOMPLETE]
            if found == "ambiguous":
                return ["% Ambiguous command."]
            if found:
                handler, args = found
                previous = self.mode
                if table_mode == "config" and _mode is None and self.mode != "config":
                    self.mode = "config"                      # a global command leaves the sub-mode, like IOS
                out = getattr(self, "_c_" + handler)(*args) or []
                if out and out[0].startswith("%") and table_mode == "config":
                    self.mode = previous                      # a failed command doesn't change the mode
                return out
        return [INVALID]

    @staticmethod
    def _match(table, low, orig):
        """Find the command typed in `low`. Returns (handler name, args), 'incomplete', 'ambiguous' or None."""
        def word_ok(part, word):
            return any(alt.startswith(word) for alt in part.split("|"))

        hits = []
        for pattern in table:
            args, i = [], 0
            for part in pattern:
                if i >= len(low):
                    break
                if part == "<rest>":
                    args.append(" ".join(orig[i:]))
                    i = len(low)
                elif part.startswith("<"):
                    args.append(orig[i])
                    i += 1
                elif word_ok(part, low[i]):
                    args.append(next(alt for alt in part.split("|") if alt.startswith(low[i])))
                    i += 1
                else:
                    break
            else:
                if i == len(low):
                    hits.append((pattern, args))
        if not hits:
            for pattern in table:                          # what was typed is the start of a longer command
                if len(low) < len(pattern) and all(
                        part.startswith("<") or word_ok(part, w) for part, w in zip(pattern, low)):
                    return "incomplete"
            return None
        exact = [h for h in hits if all(p.startswith("<") or w in p.split("|") for p, w in zip(h[0], low))]
        pick = exact or hits
        if len({tuple(p for p in h[0] if not p.startswith("<")) for h in pick}) > 1:
            return "ambiguous"
        pattern, args = pick[0]
        key = "_".join(re.sub(r"\W", "_", p) for p in pattern if not p.startswith("<") and "|" not in p)
        return key, [a for p, a in zip(pattern, args) if p.startswith("<") or "|" in p]

    # ---------------------------------------------------------- handlers
    def _c_enable(self):
        self.mode = "priv"

    def _c_disable(self):
        self.mode = "user"

    def _c_configure_terminal(self):
        self.mode = "config"
        return ["Enter configuration commands, one per line.  End with CNTL/Z."]

    def _c_exit(self):
        self.mode = {"priv": "user", "config": "priv"}.get(self.mode, "config" if self.mode != "user" else "user")

    def _c_end(self):
        self.mode = "priv"

    def _c_hostname(self, name):
        if not re.match(r"^[A-Za-z][\w-]*$", name):
            return [INVALID]
        self.hostname = name

    def _c_interface(self, text):
        raw = text
        name = norm_if(text)
        if name is None and self.kind:
            return ["% Invalid interface " + raw]
        if name not in self.ifaces:
            if name.startswith(("Loopback", "Vlan")):
                self._add_if(name, shut=name.startswith("Vlan"))
            else:
                return ["% Invalid interface " + raw]
        self.cur, self.mode = name, "if"

    def _c_ip_address(self, ip, mask):
        if not (_ip(ip) and _mask(mask)):
            return [INVALID]
        self.ifaces[self.cur].update(ip=ip, mask=mask)

    def _c_shutdown(self):
        self.ifaces[self.cur]["shut"] = True

    def _c_no_shutdown(self):
        self.ifaces[self.cur]["shut"] = False

    def _c_description(self, text):
        self.ifaces[self.cur]["desc"] = text

    def _c_switchport_mode(self, mode):
        if self.kind != "switch":
            return [INVALID]
        self.ifaces[self.cur]["swmode"] = mode

    def _c_switchport_access_vlan(self, vid):
        if self.kind != "switch" or not vid.isdigit() or not 1 <= int(vid) <= 4094:
            return [INVALID]
        out = []
        if int(vid) not in self.vlans:
            self.vlans[int(vid)] = f"VLAN{int(vid):04d}"
            out.append(f"% Access VLAN does not exist. Creating vlan {vid}")
        self.ifaces[self.cur].update(vlan=int(vid), swmode=self.ifaces[self.cur]["swmode"] or "access")
        return out

    def _c_ip_access_group(self, num, direction):
        self.ifaces[self.cur]["acl"] = (num, direction)

    def _c_ip_route(self, net, mask, hop):
        if not (_ip(net) and _mask(mask) and _ip(hop)):
            return [INVALID]
        self.routes.append((net, mask, hop))

    def _c_ip_default_gateway(self, ip):
        if not _ip(ip):
            return [INVALID]
        self.gateway = ip

    def _c_vlan(self, vid):
        if not vid.isdigit() or not 1 <= int(vid) <= 4094:
            return [INVALID]
        self.vlans.setdefault(int(vid), f"VLAN{int(vid):04d}")
        self.cur_vlan, self.mode = int(vid), "vlan"

    def _c_name(self, name):
        self.vlans[self.cur_vlan] = name

    def _c_enable_secret(self, pw):
        self.secret = pw

    def _c_service_password_encryption(self):
        self.pw_enc = True

    def _c_line_console(self, _n):
        self.mode = "line"

    def _c_password(self, pw):
        self.console["password"] = pw

    def _c_login(self):
        self.console["login"] = True

    def _c_router_ospf(self, pid):
        if not pid.isdigit():
            return [INVALID]
        self.ospf.setdefault(int(pid), {"networks": [], "id": None})
        self.cur_ospf, self.mode = int(pid), "router"

    def _c_network_area(self, ip, wild, n):
        if not (_ip(ip) and _wildcard(wild) and n.isdigit()):
            return [INVALID]
        self.ospf[self.cur_ospf]["networks"].append((ip, wild, int(n)))

    def _c_router_id(self, ip):
        if not _ip(ip):
            return [INVALID]
        self.ospf[self.cur_ospf]["id"] = ip

    def _c_access_list(self, num, action, rest):
        if not (num.isdigit() and 1 <= int(num) <= 99):
            return [INVALID]
        parts = rest.split()
        if parts[:1] == ["any"] and len(parts) == 1:
            src = "any"
        elif parts[:1] == ["host"] and len(parts) == 2 and _ip(parts[1]):
            src = "host " + parts[1]
        elif len(parts) == 2 and _ip(parts[0]) and _wildcard(parts[1]):
            src = f"{parts[0]} {parts[1]}"
        elif len(parts) == 1 and _ip(parts[0]):
            src = "host " + parts[0]
        else:
            return [INVALID]
        self.acls.setdefault(int(num), []).append((action, src))

    def _c_copy_running_config_startup_config(self):
        self.saved = True
        return ["Destination filename [startup-config]?", "Building configuration...", "[OK]"]

    _c_write_memory = _c_write = _c_copy_running_config_startup_config

    def _c_do(self, rest):
        return self.execute(rest, _mode="priv")

    def _c_show_running_config(self):
        out = ["Building configuration...", "", "!", f"hostname {self.hostname}", "!"]
        if self.secret:
            out += ["enable secret 5 <hidden>", "!"]
        if self.pw_enc:
            out += ["service password-encryption", "!"]
        for vid, name in sorted(self.vlans.items()):
            if vid != 1:
                out += [f"vlan {vid}", f" name {name}", "!"]
        for name, i in self.ifaces.items():
            out.append(f"interface {name}")
            if i["desc"]:
                out.append(f" description {i['desc']}")
            if self.kind == "switch" and not name.startswith("Vlan"):
                if i["swmode"]:
                    out.append(f" switchport mode {i['swmode']}")
                if i["vlan"] != 1:
                    out.append(f" switchport access vlan {i['vlan']}")
            out.append(f" ip address {i['ip']} {i['mask']}" if i["ip"] else " no ip address")
            if i["acl"]:
                out.append(f" ip access-group {i['acl'][0]} {i['acl'][1]}")
            out += [" shutdown" if i["shut"] else " no shutdown", "!"]
        for pid, o in self.ospf.items():
            out.append(f"router ospf {pid}")
            if o["id"]:
                out.append(f" router-id {o['id']}")
            out += [f" network {a} {b} area {c}" for a, b, c in o["networks"]] + ["!"]
        out += [f"ip route {a} {b} {c}" for a, b, c in self.routes]
        if self.gateway:
            out.append(f"ip default-gateway {self.gateway}")
        for num, rules in self.acls.items():
            out += [f"access-list {num} {a} {s}" for a, s in rules]
        if self.console["password"] or self.console["login"]:
            out.append("line con 0")
            out += ([f" password {self.console['password']}"] if self.console["password"] else [])
            out += ([" login"] if self.console["login"] else [])
        return out + ["!", "end"]

    def _c_show_ip_interface_brief(self):
        out = [f"{'Interface':<24}{'IP-Address':<16}{'Status':<23}Protocol"]
        for name, i in self.ifaces.items():
            up = not i["shut"]
            out.append(f"{name:<24}{(i['ip'] or 'unassigned'):<16}{'up' if up else 'administratively down':<23}"
                       f"{'up' if up and i['ip'] else 'down'}")
        return out

    def _c_show_vlan_brief(self):
        out = ["VLAN Name                             Ports", "---- -------------------------------- -------"]
        for vid, name in sorted(self.vlans.items()):
            ports = ", ".join(_short(n) for n, i in self.ifaces.items() if i["vlan"] == vid and not n.startswith("Vlan"))
            out.append(f"{vid:<4} {name:<32} {ports}")
        return out

    def _c_show_ip_route(self):
        out = ["Codes: C - connected, S - static, O - OSPF", ""]
        for name, i in self.ifaces.items():
            if i["ip"] and not i["shut"]:
                net = ipaddress.IPv4Network(f"{i['ip']}/{i['mask']}", strict=False)
                out.append(f"C    {net} is directly connected, {name}")
        out += [f"S    {ipaddress.IPv4Network(f'{a}/{b}', strict=False)} [1/0] via {c}" for a, b, c in self.routes]
        return out


def run_script(device, text):
    """Run typed commands. Returns the transcript (a list of lines)."""
    transcript = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("!"):
            continue
        transcript.append(device.prompt() + line)
        transcript.extend(device.execute(line))
    return transcript


def check_lab(lab, text):
    """Run `text` on a fresh device and test it. Returns (transcript, [(description, ok, expected, got), ...])."""
    device = Device(lab["device"], lab["interfaces"])
    transcript = run_script(device, text)
    rows = []
    for description, expected, test in lab["checks"]:
        ok, got = test(device)
        rows.append((description, bool(ok), expected, got))
    return transcript, rows