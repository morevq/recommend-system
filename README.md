# recommend-system

В работе я реализовала рекомендательную систему на основе графовой коллаборативной фильтрации.
Данные представляются в виде двудольного графа, где пользователи и фильмы являются вершинами, а за оценки отвечают веса ребер

Для построения рекоммендаций для пользователя запускается большое количество случаных блужданий по графу,
где переходы переходы выбираются с ревоятностью, которая пропроциональна оценке. И таким образом получается, что фильмы,
в которые случайные блуждания попадают чаще всего, считаются наиболее релевантными.

Параллелизация выполнена с помощью MPI. Где общее количество случайных блужданий делится между процессами и каждый процесс независимо считает локальные рекомендации. После этого результаты собираются на главном процессе с помощью gather и объединяются через Counter.

Для измерения эффективности считается время последовательного запуска и время параллельного MPI-запуска, после чего расчитывается коэффициент ускорения.


## для запуска использовалась команда:
mpirun -np 4 python recommend_mpi.py                             

## результат запуска:                          
loading data
loaded
users: 610
movies: 9742
ratings: 100836

start
user: 1
total walks: 1500000
processes: 4

user top rated movies:
Seven (a.k.a. Se7en) (1995) 5.0
Usual Suspects, The (1995) 5.0
Bottle Rocket (1996) 5.0

sequential version...
time without MPI: 85.1935 s.

sequential recommendations:
Shawshank Redemption, The (1994) 5335
Terminator 2: Judgment Day (1991) 4167
Godfather, The (1972) 3519
Sixth Sense, The (1999) 3101
Apollo 13 (1995) 3047

parallel MPI version...
time with MPI: 24.013 s.
processes: 4
speedup: 3.55

MPI recommendations:
Shawshank Redemption, The (1994) 5080
Terminator 2: Judgment Day (1991) 3849
Godfather, The (1972) 3478
Twelve Monkeys (a.k.a. 12 Monkeys) (1995) 3026
Sixth Sense, The (1999) 3023