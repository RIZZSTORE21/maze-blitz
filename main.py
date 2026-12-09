import sys
import os

# Translate table built once at import: '#' -> 0, '.', 'S', 'E' -> 1 (open).
_TAB = bytes.maketrans(b"#SE.", b"\x00\x01\x01\x01")


def solve(data):
    # Fast token parse: data.split() is C-speed. Tokens are T, then per maze
    # R, C, then R row strings (no spaces inside a row).
    toks = data.split()
    if not toks:
        return ""
    t = int(toks[0])
    pos = 1
    out = []
    append_out = out.append

    tab = _TAB

    for _ in range(t):
        r = int(toks[pos]); c = int(toks[pos + 1]); pos += 2
        w = c + 2
        n = (r + 2) * w
        grid = bytearray(n)
        s = -1
        e = -1
        base = pos
        for ri in range(r):
            row = toks[base + ri]
            grid[(ri + 1) * w + 1:(ri + 1) * w + 1 + c] = row.translate(tab)
            # S / E are rare (one each); find() is C-speed.
            j = row.find(b'S')
            if j >= 0:
                s = (ri + 1) * w + 1 + j
            j = row.find(b'E')
            if j >= 0:
                e = (ri + 1) * w + 1 + j
        pos += r

        # Bidirectional BFS, level-ordered (always expand the side whose
        # current level is smaller), over flat indices in a wall-padded grid.
        # d[i]: 0 = unvisited, >0 = dist from S + 1, <0 = -(dist from E + 1).
        d = [0] * n
        d[s] = 1
        d[e] = -1
        fs = [s]
        fe = [e]
        ls = 0  # distance of the nodes in fs
        le = 0  # distance of the nodes in fe
        ans = -1
        g = grid
        while fs and fe:
            if ls <= le:
                # Expand S side one level.
                ls += 1
                nd = ls + 1  # d value for newly reached nodes
                nxt = []
                ap = nxt.append
                for u in fs:
                    du = d[u]
                    v = u - 1
                    dv = d[v]
                    if dv == 0:
                        if g[v]:
                            d[v] = nd
                            ap(v)
                    elif dv < 0:
                        ans = du - dv - 1
                        break
                    v = u + 1
                    dv = d[v]
                    if dv == 0:
                        if g[v]:
                            d[v] = nd
                            ap(v)
                    elif dv < 0:
                        ans = du - dv - 1
                        break
                    v = u - w
                    dv = d[v]
                    if dv == 0:
                        if g[v]:
                            d[v] = nd
                            ap(v)
                    elif dv < 0:
                        ans = du - dv - 1
                        break
                    v = u + w
                    dv = d[v]
                    if dv == 0:
                        if g[v]:
                            d[v] = nd
                            ap(v)
                    elif dv < 0:
                        ans = du - dv - 1
                        break
                if ans >= 0:
                    break
                fs = nxt
            else:
                # Expand E side one level.
                le += 1
                nd = -(le + 1)  # d value for newly reached nodes
                nxt = []
                ap = nxt.append
                for u in fe:
                    du = d[u]  # negative
                    v = u - 1
                    dv = d[v]
                    if dv == 0:
                        if g[v]:
                            d[v] = nd
                            ap(v)
                    elif dv > 0:
                        ans = dv - du - 1
                        break
                    v = u + 1
                    dv = d[v]
                    if dv == 0:
                        if g[v]:
                            d[v] = nd
                            ap(v)
                    elif dv > 0:
                        ans = dv - du - 1
                        break
                    v = u - w
                    dv = d[v]
                    if dv == 0:
                        if g[v]:
                            d[v] = nd
                            ap(v)
                    elif dv > 0:
                        ans = dv - du - 1
                        break
                    v = u + w
                    dv = d[v]
                    if dv == 0:
                        if g[v]:
                            d[v] = nd
                            ap(v)
                    elif dv > 0:
                        ans = dv - du - 1
                        break
                if ans >= 0:
                    break
                fe = nxt
        append_out(str(ans))
    return "\n".join(out) + "\n"


def main():
    # Grading runs the entry once per case with /input/<id>.in mounted and
    # expects /output/<id>.out. Standard input is closed there and stdout is
    # not read. The listing's sample check instead pipes stdin/stdout, so
    # support both: file mode when an /input/*.in file exists, else stdin.
    in_path = None
    out_path = None
    try:
        names = sorted(os.listdir("/input"))
        for name in names:
            if name.endswith(".in"):
                in_path = "/input/" + name
                out_path = "/output/" + name[:-3] + ".out"
                break
    except OSError:
        pass
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
        res = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "wb") as f:
            f.write(res.encode())
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
