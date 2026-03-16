#!/usr/bin/env python3
"""hostctl - Manage /etc/hosts entries."""
import argparse, sys, os, re

HOSTS = '/etc/hosts'

def read_hosts():
    with open(HOSTS) as f: return f.readlines()

def write_hosts(lines):
    with open(HOSTS, 'w') as f: f.writelines(lines)

def parse_line(line):
    stripped = line.strip()
    if not stripped or stripped.startswith('#'): return None
    parts = stripped.split()
    if len(parts) >= 2:
        return {'ip': parts[0], 'hosts': parts[1:], 'line': line}
    return None

def main():
    p = argparse.ArgumentParser(description='/etc/hosts manager')
    sub = p.add_subparsers(dest='cmd')
    
    ls = sub.add_parser('list', help='List entries')
    ls.add_argument('-a', '--all', action='store_true', help='Include comments')
    
    ad = sub.add_parser('add', help='Add entry')
    ad.add_argument('ip')
    ad.add_argument('hostname', nargs='+')
    
    rm = sub.add_parser('remove', help='Remove entry')
    rm.add_argument('hostname')
    
    sr = sub.add_parser('search', help='Search entries')
    sr.add_argument('pattern')
    
    bk = sub.add_parser('block', help='Block domain (point to 0.0.0.0)')
    bk.add_argument('domains', nargs='+')
    
    ub = sub.add_parser('unblock', help='Unblock domain')
    ub.add_argument('domains', nargs='+')
    
    args = p.parse_args()
    if not args.cmd: args.cmd = 'list'; args.all = False
    
    if args.cmd == 'list':
        for line in read_hosts():
            entry = parse_line(line)
            if entry:
                print(f"  {entry['ip']:<18} {' '.join(entry['hosts'])}")
            elif args.all and line.strip():
                print(f"  {line.rstrip()}")
    
    elif args.cmd == 'search':
        pat = re.compile(args.pattern, re.I)
        for line in read_hosts():
            entry = parse_line(line)
            if entry and (pat.search(entry['ip']) or any(pat.search(h) for h in entry['hosts'])):
                print(f"  {entry['ip']:<18} {' '.join(entry['hosts'])}")
    
    elif args.cmd == 'add':
        lines = read_hosts()
        new_line = f"{args.ip}\t{' '.join(args.hostname)}\n"
        lines.append(new_line)
        write_hosts(lines)
        print(f"Added: {args.ip} → {' '.join(args.hostname)}")
    
    elif args.cmd == 'remove':
        lines = read_hosts()
        new_lines = []
        removed = 0
        for line in lines:
            entry = parse_line(line)
            if entry and args.hostname in entry['hosts']:
                removed += 1
            else:
                new_lines.append(line)
        write_hosts(new_lines)
        print(f"Removed {removed} entries for {args.hostname}")
    
    elif args.cmd == 'block':
        lines = read_hosts()
        for domain in args.domains:
            lines.append(f"0.0.0.0\t{domain}\n")
            print(f"  Blocked: {domain}")
        write_hosts(lines)
    
    elif args.cmd == 'unblock':
        lines = read_hosts()
        new_lines = [l for l in lines if not any(d in l for d in args.domains)]
        write_hosts(new_lines)
        print(f"Unblocked: {', '.join(args.domains)}")

if __name__ == '__main__':
    main()
