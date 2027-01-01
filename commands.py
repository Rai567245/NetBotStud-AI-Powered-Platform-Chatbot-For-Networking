"""A reference of networking commands. Each line is:  command :: mode :: what it does :: example (optional)"""
from app.netlab import Device

MODE_NAMES = {
    "user": "User EXEC mode (Router>)", "priv": "Privileged EXEC mode (Router#)",
    "config": "Global configuration mode (Router(config)#)", "if": "Interface configuration mode (Router(config-if)#)",
    "line": "Line configuration mode (Router(config-line)#)", "router": "Routing protocol mode (Router(config-router)#)",
    "vlan": "VLAN configuration mode (Switch(config-vlan)#)", "dhcp": "DHCP pool mode (Router(dhcp-config)#)",
    "acl": "Named ACL mode (Router(config-ext-nacl)#)", "any": "Any mode",
    "linux": "Linux terminal", "cmd": "Windows Command Prompt", "ps": "Windows PowerShell", "py": "Python",
}
OS_LABELS = {"ios": "Cisco IOS", "linux": "Linux", "win": "Windows", "py": "Python"}

_DATA = {
("ios", "Navigation and modes"): """
enable :: user :: Enter privileged EXEC mode
disable :: priv :: Return to user EXEC mode
configure terminal :: priv :: Enter global configuration mode
exit :: any :: Go back one mode level
end :: config :: Return straight to privileged EXEC (same as Ctrl+Z)
? :: any :: Show the commands or options available here :: show ?
do <command> :: config :: Run an EXEC command from a configuration mode :: do show ip interface brief
terminal length 0 :: priv :: Show full output without --More-- pauses
show history :: priv :: List the commands you typed recently
""",
("ios", "Basic setup"): """
hostname <name> :: config :: Set the device name :: hostname R1
enable secret <password> :: config :: Set the encrypted privileged EXEC password :: enable secret cisco123
enable password <password> :: config :: Set a plain-text privileged password (prefer enable secret) :: enable password cisco
service password-encryption :: config :: Lightly encrypt plain-text passwords in the config
banner motd # <message> # :: config :: Set the login message :: banner motd #Authorized access only#
no ip domain-lookup :: config :: Stop mistyped commands being treated as hostnames
ip domain-name <domain> :: config :: Set the domain name (needed to make SSH keys) :: ip domain-name lab.local
crypto key generate rsa :: config :: Create RSA keys for SSH :: crypto key generate rsa modulus 2048
ip ssh version 2 :: config :: Use SSH version 2
username <name> secret <password> :: config :: Create a local user :: username admin secret cisco123
line console 0 :: config :: Configure the console port
line vty 0 4 :: config :: Configure the remote login lines (Telnet and SSH)
password <password> :: line :: Set the line password :: password cisco
login :: line :: Require the line password
login local :: line :: Check the local username database instead
transport input ssh :: line :: Allow only SSH on the VTY lines
exec-timeout <min> <sec> :: line :: Log out idle sessions :: exec-timeout 5 0
logging synchronous :: line :: Stop log messages breaking what you are typing
copy running-config startup-config :: priv :: Save the configuration (short: copy run start)
write memory :: priv :: Save the configuration (short: wr)
erase startup-config :: priv :: Delete the saved configuration
reload :: priv :: Restart the device
clock set <hh:mm:ss> <day> <month> <year> :: priv :: Set the clock :: clock set 14:30:00 5 March 2025
""",
("ios", "Interfaces"): """
interface <type><number> :: config :: Enter interface configuration mode :: interface gigabitethernet0/0
interface range <range> :: config :: Configure several ports at once :: interface range fastethernet0/1 - 24
interface loopback <n> :: config :: Create a loopback interface :: interface loopback 0
interface vlan <id> :: config :: Create or enter a switch virtual interface (SVI) :: interface vlan 1
ip address <ip> <mask> :: if :: Set an IPv4 address :: ip address 192.168.1.1 255.255.255.0
ip address dhcp :: if :: Get the address from a DHCP server
no ip address :: if :: Remove the IP address
no shutdown :: if :: Turn the interface on
shutdown :: if :: Turn the interface off
description <text> :: if :: Label the interface :: description Link to ISP
speed <10|100|1000|auto> :: if :: Set the port speed :: speed 100
duplex <full|half|auto> :: if :: Set the duplex mode :: duplex full
mtu <bytes> :: if :: Set the MTU :: mtu 1500
bandwidth <kbps> :: if :: Set the bandwidth value used by routing metrics :: bandwidth 100000
clock rate <bps> :: if :: Set the clock on a serial DCE link :: clock rate 64000
ipv6 address <address>/<prefix> :: if :: Set an IPv6 address :: ipv6 address 2001:db8:1::1/64
ipv6 unicast-routing :: config :: Turn on IPv6 routing
""",
("ios", "Verification (show)"): """
show running-config :: priv :: Show the active configuration
show startup-config :: priv :: Show the saved configuration
show ip interface brief :: priv :: One line of status for every interface
show interfaces :: priv :: Detailed status and counters :: show interfaces gigabitethernet0/0
show interfaces status :: priv :: Switch port status, VLAN, speed and duplex
show interfaces trunk :: priv :: Show trunk ports and the VLANs they carry
show interfaces description :: priv :: Show each interface's description and state
show ip route :: priv :: Show the routing table
show version :: priv :: IOS version, uptime, memory and configuration register
show vlan brief :: priv :: List VLANs and the ports in each
show mac address-table :: priv :: MAC addresses the switch has learned, by port
show ip arp :: priv :: Show the ARP table
show cdp neighbors :: priv :: List directly connected Cisco devices
show cdp neighbors detail :: priv :: Include neighbour IP addresses and IOS versions
show lldp neighbors :: priv :: List directly connected neighbours using LLDP
show spanning-tree :: priv :: Show the STP root bridge, port roles and states
show etherchannel summary :: priv :: Show the status of port-channels
show ip protocols :: priv :: Show active routing protocols and their settings
show ip ospf neighbor :: priv :: List OSPF neighbours and their state
show ip ospf interface brief :: priv :: OSPF interfaces with area and cost
show ip eigrp neighbors :: priv :: List EIGRP neighbours
show ip bgp summary :: priv :: BGP neighbours and prefixes received
show access-lists :: priv :: Show ACLs and how many packets matched each rule
show ip nat translations :: priv :: Show active NAT translations
show port-security :: priv :: Show port-security status for the switch
show ip dhcp binding :: priv :: Show the DHCP leases handed out
show ntp status :: priv :: Check whether the clock is synchronised
show clock :: priv :: Show the date and time
show flash: :: priv :: List the files in flash (IOS images)
show users :: priv :: Show who is logged in
show logging :: priv :: Show the log buffer
show ip ssh :: priv :: Show SSH status and version
show tech-support :: priv :: Collect a lot of diagnostic output for support
show running-config | include <text> :: priv :: Show only the lines containing some text :: show running-config | include hostname
show running-config | section <text> :: priv :: Show one section of the config :: show running-config | section ospf
""",
("ios", "Routing"): """
ip route <network> <mask> <next-hop> :: config :: Add a static route :: ip route 10.10.0.0 255.255.0.0 192.168.1.2
ip route 0.0.0.0 0.0.0.0 <next-hop> :: config :: Add a default route :: ip route 0.0.0.0 0.0.0.0 192.168.1.254
ip default-gateway <ip> :: config :: Set the default gateway on a layer 2 switch :: ip default-gateway 192.168.1.1
ip routing :: config :: Turn a layer 3 switch into a router
ipv6 route <prefix> <next-hop> :: config :: Add an IPv6 static route :: ipv6 route 2001:db8:2::/64 2001:db8:1::2
router ospf <process-id> :: config :: Start OSPF :: router ospf 1
router-id <id> :: router :: Set the OSPF router ID :: router-id 1.1.1.1
network <ip> <wildcard> area <n> :: router :: Advertise a network in OSPF :: network 192.168.1.0 0.0.0.255 area 0
passive-interface <interface> :: router :: Stop routing updates leaving an interface :: passive-interface gigabitethernet0/1
default-information originate :: router :: Advertise a default route into OSPF
auto-cost reference-bandwidth <Mbps> :: router :: Scale OSPF cost for fast links :: auto-cost reference-bandwidth 10000
ip ospf cost <n> :: if :: Set the OSPF cost of an interface :: ip ospf cost 10
ip ospf hello-interval <seconds> :: if :: Change the OSPF hello timer :: ip ospf hello-interval 5
router eigrp <as-number> :: config :: Start EIGRP :: router eigrp 100
router rip :: config :: Start RIP (then use version 2)
version 2 :: router :: Use RIP version 2
no auto-summary :: router :: Turn off automatic summarisation
router bgp <as-number> :: config :: Start BGP :: router bgp 65001
neighbor <ip> remote-as <as-number> :: router :: Define a BGP neighbour :: neighbor 203.0.113.2 remote-as 65002
maximum-paths <n> :: router :: Load-balance across equal-cost routes :: maximum-paths 4
redistribute static :: router :: Inject static routes into the routing protocol
""",
("ios", "Switching and VLANs"): """
vlan <id> :: config :: Create a VLAN and enter VLAN configuration :: vlan 10
name <vlan-name> :: vlan :: Name a VLAN :: name Sales
switchport mode access :: if :: Make the port an access port
switchport mode trunk :: if :: Make the port a trunk
switchport access vlan <id> :: if :: Put an access port in a VLAN :: switchport access vlan 10
switchport trunk allowed vlan <list> :: if :: Limit the VLANs a trunk carries :: switchport trunk allowed vlan 10,20
switchport trunk native vlan <id> :: if :: Set the untagged VLAN on a trunk :: switchport trunk native vlan 99
switchport voice vlan <id> :: if :: Set the voice VLAN for IP phones :: switchport voice vlan 150
switchport nonegotiate :: if :: Turn off DTP negotiation
spanning-tree mode rapid-pvst :: config :: Use rapid spanning tree
spanning-tree vlan <id> priority <n> :: config :: Make this switch the root bridge :: spanning-tree vlan 1 priority 4096
spanning-tree portfast :: if :: Skip the STP delay on access ports
spanning-tree bpduguard enable :: if :: Shut the port down if a BPDU arrives
interface port-channel <n> :: config :: Configure a bundled link :: interface port-channel 1
channel-group <n> mode active :: if :: Join an EtherChannel using LACP :: channel-group 1 mode active
switchport port-security :: if :: Turn on port security
switchport port-security maximum <n> :: if :: Limit the MAC addresses on a port :: switchport port-security maximum 2
switchport port-security mac-address sticky :: if :: Learn and remember MAC addresses
switchport port-security violation <shutdown|restrict|protect> :: if :: Choose what happens on a violation :: switchport port-security violation restrict
vtp mode <server|client|transparent> :: config :: Set the VTP mode :: vtp mode transparent
clear mac address-table dynamic :: priv :: Clear the learned MAC addresses
""",
("ios", "Services (DHCP, NAT, NTP)"): """
ip dhcp pool <name> :: config :: Create a DHCP pool :: ip dhcp pool LAN
network <ip> <mask> :: dhcp :: Set the pool's network :: network 192.168.1.0 255.255.255.0
default-router <ip> :: dhcp :: Gateway given to clients :: default-router 192.168.1.1
dns-server <ip> :: dhcp :: DNS server given to clients :: dns-server 8.8.8.8
ip dhcp excluded-address <first> <last> :: config :: Keep addresses out of the pool :: ip dhcp excluded-address 192.168.1.1 192.168.1.10
ip helper-address <ip> :: if :: Relay DHCP broadcasts to a server :: ip helper-address 10.0.0.10
ntp server <ip> :: config :: Sync the clock with an NTP server :: ntp server 129.6.15.28
ip nat inside :: if :: Mark the inside interface
ip nat outside :: if :: Mark the outside interface
ip nat pool <name> <first> <last> netmask <mask> :: config :: Define public addresses for NAT :: ip nat pool PUB 203.0.113.10 203.0.113.20 netmask 255.255.255.0
ip nat inside source list <acl> interface <interface> overload :: config :: PAT: many hosts share one public IP :: ip nat inside source list 1 interface gigabitethernet0/1 overload
snmp-server community <string> <ro|rw> :: config :: Set an SNMP community :: snmp-server community public ro
logging host <ip> :: config :: Send logs to a syslog server :: logging host 192.168.1.50
""",
("ios", "Security and ACLs"): """
access-list <1-99> <permit|deny> <source> <wildcard> :: config :: Standard ACL, filters by source address :: access-list 10 permit 192.168.1.0 0.0.0.255
access-list <100-199> <permit|deny> <protocol> <source> <destination> :: config :: Extended ACL :: access-list 101 permit tcp 192.168.1.0 0.0.0.255 any eq 80
ip access-list extended <name> :: config :: Create a named extended ACL :: ip access-list extended WEB
permit tcp <source> <destination> eq <port> :: acl :: A rule inside a named ACL :: permit tcp any any eq 443
ip access-group <acl> <in|out> :: if :: Apply an ACL to an interface :: ip access-group 10 in
access-class <acl> in :: line :: Limit who can reach the VTY lines :: access-class 10 in
no access-list <number> :: config :: Delete an ACL :: no access-list 10
""",
("ios", "Troubleshooting"): """
ping <ip> :: priv :: Test reachability :: ping 8.8.8.8
traceroute <ip> :: priv :: Show every hop to a destination :: traceroute 8.8.8.8
ssh -l <user> <ip> :: priv :: Open an SSH session to another device :: ssh -l admin 192.168.1.1
telnet <ip> :: priv :: Open a Telnet session (not encrypted) :: telnet 192.168.1.1
terminal monitor :: priv :: Show log and debug messages in an SSH or Telnet session
debug ip packet :: priv :: Show packets live (heavy, use with care)
undebug all :: priv :: Turn off all debugging
clear counters :: priv :: Reset the interface counters
""",
("linux", "Linux"): """
ip addr :: linux :: Show IP addresses :: ip addr show
ip link set <interface> up :: linux :: Turn an interface on :: ip link set eth0 up
ip route :: linux :: Show the routing table :: ip route show
ip neigh :: linux :: Show the ARP / neighbour cache
ping -c 4 <host> :: linux :: Send four pings :: ping -c 4 8.8.8.8
traceroute <host> :: linux :: Show the path to a host :: traceroute example.com
tracepath <host> :: linux :: Trace a path and discover the MTU :: tracepath example.com
mtr <host> :: linux :: Live ping and traceroute together :: mtr example.com
ss -tulpn :: linux :: List listening TCP and UDP ports with their programs
netstat -tulpn :: linux :: Older version of ss -tulpn
nslookup <name> :: linux :: Look up a DNS name :: nslookup example.com
dig <name> :: linux :: Detailed DNS query :: dig example.com
dig +short <name> :: linux :: Just the answer :: dig +short example.com
host <name> :: linux :: Simple DNS lookup :: host example.com
resolvectl status :: linux :: Show the DNS servers in use
curl -I <url> :: linux :: Fetch only the HTTP headers :: curl -I https://example.com
wget <url> :: linux :: Download a file :: wget https://example.com/file.txt
nmap -sn <network> :: linux :: Ping sweep: find live hosts :: nmap -sn 192.168.1.0/24
nmap -p <ports> <host> :: linux :: Scan for open ports :: nmap -p 1-1024 192.168.1.1
nc -zv <host> <port> :: linux :: Test whether a TCP port is open :: nc -zv 192.168.1.1 22
tcpdump -i <interface> :: linux :: Capture packets :: tcpdump -i eth0 port 53
arp -a :: linux :: Show the ARP table
hostname -I :: linux :: Show this machine's IP addresses
ifconfig :: linux :: Older way to show interfaces (use ip addr)
route -n :: linux :: Older way to show routes (use ip route)
nmcli device status :: linux :: Show NetworkManager devices
whois <domain> :: linux :: Look up who owns a domain :: whois example.com
ssh <user>@<host> :: linux :: Log in over SSH :: ssh admin@192.168.1.1
iptables -L -n -v :: linux :: List firewall rules
ufw status :: linux :: Show the Ubuntu firewall status
""",
("win", "Windows"): """
ipconfig /all :: cmd :: Full IP configuration of every adapter
ipconfig /release :: cmd :: Give up the DHCP lease
ipconfig /renew :: cmd :: Ask DHCP for a new lease
ipconfig /flushdns :: cmd :: Clear the DNS cache
ipconfig /displaydns :: cmd :: Show the DNS cache
ping -n 4 <host> :: cmd :: Send four pings :: ping -n 4 8.8.8.8
ping -t <host> :: cmd :: Ping until you press Ctrl+C :: ping -t 8.8.8.8
tracert <host> :: cmd :: Show the path to a host :: tracert example.com
pathping <host> :: cmd :: Traceroute plus loss statistics per hop :: pathping example.com
nslookup <name> :: cmd :: Look up a DNS name :: nslookup example.com
netstat -ano :: cmd :: Show connections with the process ID
netstat -r :: cmd :: Show the routing table
arp -a :: cmd :: Show the ARP table
route print :: cmd :: Show the routing table
getmac :: cmd :: Show the MAC addresses
hostname :: cmd :: Show the computer name
netsh interface ip show config :: cmd :: Show IP settings from netsh
netsh wlan show profiles :: cmd :: List saved Wi-Fi networks
netsh advfirewall show allprofiles :: cmd :: Show the Windows firewall settings
Test-NetConnection <host> -Port <port> :: ps :: Test a TCP port :: Test-NetConnection example.com -Port 443
Resolve-DnsName <name> :: ps :: Look up a DNS name :: Resolve-DnsName example.com
Get-NetIPAddress :: ps :: Show IP addresses
Get-NetAdapter :: ps :: Show network adapters and their state
""",
("py", "Python for networking"): """
ipaddress.ip_network(<cidr>) :: py :: Work with a subnet :: import ipaddress\\n\\nnet = ipaddress.ip_network("192.168.1.0/24")\\nprint(net.netmask, net.num_addresses - 2)
ipaddress.ip_address(<ip>).is_private :: py :: Check if an address is private :: import ipaddress\\n\\nprint(ipaddress.ip_address("10.1.2.3").is_private)
net.subnets(new_prefix=<n>) :: py :: Split a network into smaller subnets :: import ipaddress\\n\\nnet = ipaddress.ip_network("192.168.10.0/24")\\nfor sub in net.subnets(new_prefix=26):\\n    print(sub)
net.hosts() :: py :: Iterate over the usable host addresses :: import ipaddress\\n\\nfor host in ipaddress.ip_network("192.168.1.0/29").hosts():\\n    print(host)
re.findall(<pattern>, <text>) :: py :: Pull IP addresses out of text :: import re\\n\\ntext = "R1 192.168.1.1 and R2 10.0.0.2"\\nprint(re.findall(r"\\d+\\.\\d+\\.\\d+\\.\\d+", text))
socket.gethostbyname(<name>) :: py :: Resolve a name to an IP (needs internet) :: import socket\\n\\nprint(socket.gethostbyname("example.com"))
subprocess.run([...]) :: py :: Run ping or another command from Python :: import platform\\nimport subprocess\\n\\nflag = "-n" if platform.system() == "Windows" else "-c"\\nresult = subprocess.run(["ping", flag, "1", "127.0.0.1"], capture_output=True, text=True)\\nprint(result.stdout)
ConnectHandler(**device) :: py :: Log in to a device with Netmiko (pip install netmiko) :: from netmiko import ConnectHandler\\n\\ndevice = {"device_type": "cisco_ios", "host": "192.168.1.1", "username": "admin", "password": "cisco123"}\\nwith ConnectHandler(**device) as conn:\\n    print(conn.send_command("show ip interface brief"))
""",
}


def _parse():
    entries = []
    for (os_name, category), block in _DATA.items():
        for line in block.strip().splitlines():
            parts = [p.strip() for p in line.split(" :: ")]
            cmd, mode, desc = parts[0], parts[1], parts[2]
            example = parts[3].replace("\\n", "\n") if len(parts) > 3 else cmd
            entries.append({"os": os_name, "cat": category, "cmd": cmd, "mode": mode, "desc": desc, "ex": example})
    return entries


COMMANDS = _parse()


def categories(os_name="all"):
    seen = []
    for e in COMMANDS:
        if os_name in ("all", e["os"]) and e["cat"] not in seen:
            seen.append(e["cat"])
    return seen


def search(query="", os_name="all", category=None):
    words = query.lower().split()
    out = []
    for e in COMMANDS:
        if os_name != "all" and e["os"] != os_name:
            continue
        if category and e["cat"] != category:
            continue
        hay = f"{e['cmd']} {e['desc']} {e['cat']} {OS_LABELS[e['os']]}".lower()
        if all(w in hay for w in words):
            out.append(e)
    return out


def lab_supported(entry):
    """True if the first line of the example works in the lab simulator."""
    if entry["os"] != "ios":
        return False
    switch = entry["cat"] == "Switching and VLANs"
    device = Device("switch" if switch else "router", ["FastEthernet0/1"] if switch else ["GigabitEthernet0/0"])
    setup = {"user": [], "priv": ["enable"], "any": ["enable"], "config": ["enable", "configure terminal"]}
    nested = {"if": "interface fastethernet0/1" if switch else "interface g0/0", "line": "line console 0",
              "router": "router ospf 1", "vlan": "vlan 10"}
    mode = entry["mode"]
    if mode in nested:
        steps = ["enable", "configure terminal", nested[mode]]
    elif mode in setup:
        steps = setup[mode]
    else:
        return False
    for line in steps:
        device.execute(line)
    first = entry["ex"].splitlines()[0]
    return not any(o.startswith("%") for o in device.execute(first))