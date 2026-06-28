from mpi4py import MPI
from collections import Counter
import urllib.request, zipfile, io, random, time, csv


def load():
    print("loading data")

    url = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"

    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(url).read()))

    u2m = {}
    m2u = {}
    names = {}

    with z.open("ml-latest-small/movies.csv") as f:
        reader = csv.reader(io.TextIOWrapper(f, encoding="utf-8"))
        next(reader)
        for row in reader:
            names[int(row[0])] = row[1]

    with z.open("ml-latest-small/ratings.csv") as f:
        reader = csv.reader(io.TextIOWrapper(f, encoding="utf-8"))
        next(reader)
        for row in reader:
            u = int(row[0])
            m = int(row[1])
            rate = float(row[2])

            u2m.setdefault(u, []).append((m, rate))
            m2u.setdefault(m, []).append((u, rate))

    print("loaded")
    print("users:", len(u2m))
    print("movies:", len(names))
    print("ratings:", sum(len(v) for v in u2m.values()))

    return u2m, m2u, names


def walk(user, u2m, m2u, cnt, steps=3):
    res = Counter()

    if user not in u2m:
        return res

    for _ in range(cnt):
        x = user
        is_movie = False

        for _ in range(steps):
            if is_movie:
                edges = m2u.get(x, [])
            else:
                edges = u2m.get(x, [])

            if not edges:
                break

            x = random.choices(
                [i[0] for i in edges],
                weights=[i[1] for i in edges],
                k=1
            )[0]

            is_movie = not is_movie

        if is_movie:
            res[x] += 1

    return res


def remove_watched(res, watched):
    res = Counter(res)
    for m in list(res):
        if m in watched:
            del res[m]
    return res


def print_top(res, names, n=5):
    for m, score in sorted(res.items(), key=lambda x: x[1], reverse=True)[:n]:
        print(names.get(m, str(m)), score)


def main():
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()

    random.seed(42 + rank)

    if rank == 0:
        data = load()
    else:
        data = None

    u2m, m2u, names = comm.bcast(data, root=0)

    user = 1
    total = 1500000

    base = total // size
    rem = total % size
    part = base + (1 if rank < rem else 0)

    if rank == 0:
        print()
        print("start")
        print("user:", user)
        print("total walks:", total)
        print("processes:", size)

        print()
        print("user top rated movies:")
        for m, r in sorted(u2m[user], key=lambda x: x[1], reverse=True)[:3]:
            print(names.get(m, str(m)), r)

        print()
        print("sequential version...")
        random.seed(42)
        t = MPI.Wtime()
        seq_res = walk(user, u2m, m2u, total)
        seq_time = MPI.Wtime() - t

        watched = {m for m, _ in u2m[user]}
        seq_res = remove_watched(seq_res, watched)

        print("time without MPI:", round(seq_time, 4), "s.")

        print()
        print("sequential recommendations:")
        print_top(seq_res, names, 5)
    else:
        seq_time = None

    seq_time = comm.bcast(seq_time, root=0)

    comm.Barrier()

    t = MPI.Wtime()
    local = walk(user, u2m, m2u, part)
    all_res = comm.gather(local, root=0)
    comm.Barrier()

    mpi_time = MPI.Wtime() - t

    max_mpi_time = comm.reduce(mpi_time, op=MPI.MAX, root=0)

    if rank == 0:
        res = Counter()
        for x in all_res:
            res.update(x)

        watched = {m for m, _ in u2m[user]}
        res = remove_watched(res, watched)

        print()
        print("parallel MPI version...")
        print("time with MPI:", round(max_mpi_time, 4), "s.")
        print("processes:", size)
        print("speedup:", round(seq_time / max_mpi_time, 2))

        print()
        print("MPI recommendations:")
        print_top(res, names, 5)


if __name__ == "__main__":
    main()
