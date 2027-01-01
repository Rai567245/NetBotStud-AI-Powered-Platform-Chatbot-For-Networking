"""Endless subnetting questions with instant checking."""
import ipaddress
import random

KINDS = ["network", "broadcast", "first", "last", "hosts", "mask", "prefix", "same", "subnets"]


def _random_net(rng, low=20, high=29):
    prefix = rng.randint(low, high)
    first = rng.choice([10, 172, 192])
    if first == 10:
        ip = f"10.{rng.randint(0, 255)}.{rng.randint(0, 255)}.{rng.randint(1, 254)}"
    elif first == 172:
        ip = f"172.{rng.randint(16, 31)}.{rng.randint(0, 255)}.{rng.randint(1, 254)}"
    else:
        ip = f"192.168.{rng.randint(0, 255)}.{rng.randint(1, 254)}"
    return ip, prefix, ipaddress.ip_network(f"{ip}/{prefix}", strict=False)


def make_question(rng=random, kind=None):
    """A dict with the question, the right answer (text) and a short explanation."""
    kind = kind or rng.choice(KINDS)
    if kind in ("network", "broadcast", "first", "last"):
        ip, p, net = _random_net(rng)
        answers = {"network": net.network_address, "broadcast": net.broadcast_address,
                   "first": net.network_address + 1, "last": net.broadcast_address - 1}
        words = {"network": "network address", "broadcast": "broadcast address",
                 "first": "first usable host address", "last": "last usable host address"}
        why = (f"/{p} is the mask {net.netmask}. The block size is {2 ** (32 - p) if p >= 24 else 'in an earlier octet'} "
               f"addresses. The network starts at {net.network_address} and ends at {net.broadcast_address}.")
        return {"kind": kind, "question": f"What is the {words[kind]} of {ip}/{p}?", "answer": str(answers[kind]),
                "explain": why}
    if kind == "hosts":
        p = rng.randint(20, 30)
        return {"kind": kind, "question": f"How many usable hosts are in a /{p} network?",
                "answer": str(2 ** (32 - p) - 2), "explain": f"2^{32 - p} - 2 = {2 ** (32 - p) - 2}."}
    if kind == "mask":
        p = rng.randint(8, 30)
        mask = str(ipaddress.ip_network(f"0.0.0.0/{p}").netmask)
        return {"kind": kind, "question": f"What is the subnet mask for /{p}?", "answer": mask,
                "explain": f"The first {p} bits are 1s, which is {mask}."}
    if kind == "prefix":
        p = rng.randint(8, 30)
        mask = str(ipaddress.ip_network(f"0.0.0.0/{p}").netmask)
        return {"kind": kind, "question": f"What prefix length is the mask {mask}?", "answer": str(p),
                "explain": f"Count the 1 bits in {mask}: {p}."}
    if kind == "subnets":
        p = rng.randint(25, 30)
        return {"kind": kind, "question": f"How many subnets do you get by splitting a /24 into /{p} subnets?",
                "answer": str(2 ** (p - 24)), "explain": f"You borrow {p - 24} bits, so 2^{p - 24} = {2 ** (p - 24)} subnets."}
    ip, p, net = _random_net(rng, 22, 28)
    same = rng.random() < 0.5
    hosts = list(net.hosts())
    other = rng.choice(hosts) if same else ipaddress.ip_address(
        int(net.network_address) + net.num_addresses + rng.randint(1, 20))
    answer = "yes" if other in net else "no"
    return {"kind": "same", "question": f"Are {ip} and {other} in the same /{p} subnet? (yes or no)", "answer": answer,
            "explain": f"{ip}/{p} is in {net}, which covers {net.network_address} to {net.broadcast_address}."}


def check_answer(question, text):
    given = text.strip().lower().lstrip("/")
    want = question["answer"].lower()
    if question["kind"] == "same":
        given = {"y": "yes", "n": "no"}.get(given, given)
    return given == want