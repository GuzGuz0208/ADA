# Traza - variante (c), relacion `aditiva` - caso `entrada_G2_red_15_nodos`

gamma=0.5 | modo `ambos` | N=15 T=3 k=5 B=30 L=24 | politica `concentrado` | q=0.0 | semilla 20261105 | version 0.1.0

## Ronda 1

Disponibles (15): N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N13, N14, N15

### Seleccion (Parte 2)

Elegida: **voraz_ganancia**, S = {N09, N11, N13, N14, N15}, f = 145.579520, costo = 23

| paso | elegido | ganancia marginal | f acum. |
|---|---|---|---|
| 1 | N11 | 103.490000 | 103.490000 |
| 2 | N14 | 24.278250 | 127.768250 |
| 3 | N09 | 9.932737 | 137.700987 |
| 4 | N15 | 5.530613 | 143.231600 |
| 5 | N13 | 2.347920 | 145.579520 |

Topes: N09=18, N11=18, N13=18, N14=18, N15=18

### Coeficientes modificados

| nodo | a | d_W | a~ = a + gamma d_W |
|---|---|---|---|
| N09 | 9.9 | 4 | 11.9 |
| N11 | 7.6 | 4 | 9.6 |
| N13 | 8.3 | 4 | 10.3 |
| N14 | 10.1 | 4 | 12.1 |
| N15 | 9.5 | 4 | 11.5 |

### Reparto voraz con a~, unidad a unidad

| unidad | nodo | x antes | ganancia marginal | utilidad acum. |
|---|---|---|---|---|
| 1 | N14 | 0 | 8.387081 | 8.387081 |
| 2 | N09 | 0 | 8.248451 | 16.635532 |
| 3 | N15 | 0 | 7.971193 | 24.606725 |
| 4 | N13 | 0 | 7.139416 | 31.746141 |
| 5 | N11 | 0 | 6.654213 | 38.400354 |
| 6 | N14 | 1 | 4.906128 | 43.306482 |
| 7 | N09 | 1 | 4.825035 | 48.131516 |
| 8 | N15 | 1 | 4.662849 | 52.794365 |
| 9 | N13 | 1 | 4.176291 | 56.970656 |
| 10 | N11 | 1 | 3.892465 | 60.863121 |
| 11 | N14 | 2 | 3.480953 | 64.344074 |
| 12 | N09 | 2 | 3.423417 | 67.767491 |
| 13 | N15 | 2 | 3.308344 | 71.075834 |
| 14 | N13 | 2 | 2.963125 | 74.038960 |
| 15 | N11 | 2 | 2.761748 | 76.800708 |
| 16 | N14 | 3 | 2.700037 | 79.500745 |
| 17 | N09 | 3 | 2.655408 | 82.156153 |
| 18 | N15 | 3 | 2.566151 | 84.722304 |
| 19 | N13 | 3 | 2.298379 | 87.020682 |
| 20 | N14 | 4 | 2.206091 | 89.226773 |
| 21 | N09 | 4 | 2.169627 | 91.396400 |
| 22 | N11 | 3 | 2.142178 | 93.538578 |
| 23 | N15 | 4 | 2.096698 | 95.635276 |
| 24 | N13 | 4 | 1.877912 | 97.513188 |
| 25 | N14 | 5 | 1.865223 | 99.378411 |
| 26 | N09 | 5 | 1.834393 | 101.212804 |
| 27 | N15 | 5 | 1.772733 | 102.985537 |
| 28 | N11 | 4 | 1.750287 | 104.735824 |
| 29 | N14 | 6 | 1.615730 | 106.351554 |
| 30 | N09 | 6 | 1.589024 | 107.940577 |

U agrupada = 107.940577152; U sin agrupar = 107.940577152

**Reparto final:** N09=7, N11=5, N13=5, N14=7, N15=6 | U = 107.940577 (reparto de la Parte 1: U = 107.940577)

### Verificacion de restricciones

| restriccion | valor | limite | aplica | cumple |
|---|---|---|---|---|
| |S|<=k | 5 | 5 | si | SI |
| sum c<=L | 23 | 24 | si | SI |
| sum x<=B | 30 | 30 | si | SI |
| x_i<=tope_i | -11 | 0 | si | SI |
| x_i<=restante_i | [] | [] | si | SI |
| x_i>=0 entero | 5 | 0 | si | SI |
| x_i entero (tipo) | [] | [] | si | SI |
| S subconjunto de disponibles | [] | [] | si | SI |
| S sin repetidos | [] | [] | si | SI |
| S indices validos | [] | [] | si | SI |
| sum x = unidades de la traza | 30 | 30 | si | SI |
| f incremental = f directa | 2.842170943040401e-14 | 1e-09 | si | SI |

Certificado del reparto: ok = True; certificado de la seleccion (LP): ok = True

Exacto (DP): 107.940577; coherente = True

## Ronda 2

Disponibles (15): N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N13, N14, N15

### Seleccion (Parte 2)

Elegida: **voraz_ganancia**, S = {N09, N11, N13, N14, N15}, f = 145.579520, costo = 23

| paso | elegido | ganancia marginal | f acum. |
|---|---|---|---|
| 1 | N11 | 103.490000 | 103.490000 |
| 2 | N14 | 24.278250 | 127.768250 |
| 3 | N09 | 9.932737 | 137.700987 |
| 4 | N15 | 5.530613 | 143.231600 |
| 5 | N13 | 2.347920 | 145.579520 |

Topes: N09=11, N11=13, N13=13, N14=11, N15=12

### Coeficientes modificados

| nodo | a | d_W | a~ = a + gamma d_W |
|---|---|---|---|
| N09 | 9.9 | 4 | 11.9 |
| N11 | 7.6 | 4 | 9.6 |
| N13 | 8.3 | 4 | 10.3 |
| N14 | 10.1 | 4 | 12.1 |
| N15 | 9.5 | 4 | 11.5 |

### Reparto voraz con a~, unidad a unidad

| unidad | nodo | x antes | ganancia marginal | utilidad acum. |
|---|---|---|---|---|
| 1 | N14 | 0 | 8.387081 | 8.387081 |
| 2 | N09 | 0 | 8.248451 | 16.635532 |
| 3 | N15 | 0 | 7.971193 | 24.606725 |
| 4 | N13 | 0 | 7.139416 | 31.746141 |
| 5 | N11 | 0 | 6.654213 | 38.400354 |
| 6 | N14 | 1 | 4.906128 | 43.306482 |
| 7 | N09 | 1 | 4.825035 | 48.131516 |
| 8 | N15 | 1 | 4.662849 | 52.794365 |
| 9 | N13 | 1 | 4.176291 | 56.970656 |
| 10 | N11 | 1 | 3.892465 | 60.863121 |
| 11 | N14 | 2 | 3.480953 | 64.344074 |
| 12 | N09 | 2 | 3.423417 | 67.767491 |
| 13 | N15 | 2 | 3.308344 | 71.075834 |
| 14 | N13 | 2 | 2.963125 | 74.038960 |
| 15 | N11 | 2 | 2.761748 | 76.800708 |
| 16 | N14 | 3 | 2.700037 | 79.500745 |
| 17 | N09 | 3 | 2.655408 | 82.156153 |
| 18 | N15 | 3 | 2.566151 | 84.722304 |
| 19 | N13 | 3 | 2.298379 | 87.020682 |
| 20 | N14 | 4 | 2.206091 | 89.226773 |
| 21 | N09 | 4 | 2.169627 | 91.396400 |
| 22 | N11 | 3 | 2.142178 | 93.538578 |
| 23 | N15 | 4 | 2.096698 | 95.635276 |
| 24 | N13 | 4 | 1.877912 | 97.513188 |
| 25 | N14 | 5 | 1.865223 | 99.378411 |
| 26 | N09 | 5 | 1.834393 | 101.212804 |
| 27 | N15 | 5 | 1.772733 | 102.985537 |
| 28 | N11 | 4 | 1.750287 | 104.735824 |
| 29 | N14 | 6 | 1.615730 | 106.351554 |
| 30 | N09 | 6 | 1.589024 | 107.940577 |

U agrupada = 107.940577152; U sin agrupar = 107.940577152

**Reparto final:** N09=7, N11=5, N13=5, N14=7, N15=6 | U = 107.940577 (reparto de la Parte 1: U = 107.940577)

### Verificacion de restricciones

| restriccion | valor | limite | aplica | cumple |
|---|---|---|---|---|
| |S|<=k | 5 | 5 | si | SI |
| sum c<=L | 23 | 24 | si | SI |
| sum x<=B | 30 | 30 | si | SI |
| x_i<=tope_i | -4 | 0 | si | SI |
| x_i<=restante_i | [] | [] | si | SI |
| x_i>=0 entero | 5 | 0 | si | SI |
| x_i entero (tipo) | [] | [] | si | SI |
| S subconjunto de disponibles | [] | [] | si | SI |
| S sin repetidos | [] | [] | si | SI |
| S indices validos | [] | [] | si | SI |
| sum x = unidades de la traza | 30 | 30 | si | SI |
| f incremental = f directa | 2.842170943040401e-14 | 1e-09 | si | SI |

Certificado del reparto: ok = True; certificado de la seleccion (LP): ok = True

Exacto (DP): 107.940577; coherente = True

## Ronda 3

Disponibles (15): N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N13, N14, N15

### Seleccion (Parte 2)

Elegida: **voraz_ganancia**, S = {N09, N11, N13, N14, N15}, f = 145.579520, costo = 23

| paso | elegido | ganancia marginal | f acum. |
|---|---|---|---|
| 1 | N11 | 103.490000 | 103.490000 |
| 2 | N14 | 24.278250 | 127.768250 |
| 3 | N09 | 9.932737 | 137.700987 |
| 4 | N15 | 5.530613 | 143.231600 |
| 5 | N13 | 2.347920 | 145.579520 |

Topes: N09=4, N11=8, N13=8, N14=4, N15=6

### Coeficientes modificados

| nodo | a | d_W | a~ = a + gamma d_W |
|---|---|---|---|
| N09 | 9.9 | 4 | 11.9 |
| N11 | 7.6 | 4 | 9.6 |
| N13 | 8.3 | 4 | 10.3 |
| N14 | 10.1 | 4 | 12.1 |
| N15 | 9.5 | 4 | 11.5 |

### Reparto voraz con a~, unidad a unidad

| unidad | nodo | x antes | ganancia marginal | utilidad acum. |
|---|---|---|---|---|
| 1 | N14 | 0 | 8.387081 | 8.387081 |
| 2 | N09 | 0 | 8.248451 | 16.635532 |
| 3 | N15 | 0 | 7.971193 | 24.606725 |
| 4 | N13 | 0 | 7.139416 | 31.746141 |
| 5 | N11 | 0 | 6.654213 | 38.400354 |
| 6 | N14 | 1 | 4.906128 | 43.306482 |
| 7 | N09 | 1 | 4.825035 | 48.131516 |
| 8 | N15 | 1 | 4.662849 | 52.794365 |
| 9 | N13 | 1 | 4.176291 | 56.970656 |
| 10 | N11 | 1 | 3.892465 | 60.863121 |
| 11 | N14 | 2 | 3.480953 | 64.344074 |
| 12 | N09 | 2 | 3.423417 | 67.767491 |
| 13 | N15 | 2 | 3.308344 | 71.075834 |
| 14 | N13 | 2 | 2.963125 | 74.038960 |
| 15 | N11 | 2 | 2.761748 | 76.800708 |
| 16 | N14 | 3 | 2.700037 | 79.500745 |
| 17 | N09 | 3 | 2.655408 | 82.156153 |
| 18 | N15 | 3 | 2.566151 | 84.722304 |
| 19 | N13 | 3 | 2.298379 | 87.020682 |
| 20 | N11 | 3 | 2.142178 | 89.162860 |
| 21 | N15 | 4 | 2.096698 | 91.259558 |
| 22 | N13 | 4 | 1.877912 | 93.137470 |
| 23 | N15 | 5 | 1.772733 | 94.910203 |
| 24 | N11 | 4 | 1.750287 | 96.660490 |
| 25 | N13 | 5 | 1.587752 | 98.248242 |
| 26 | N11 | 5 | 1.479847 | 99.728089 |
| 27 | N13 | 6 | 1.375373 | 101.103462 |
| 28 | N11 | 6 | 1.281901 | 102.385363 |
| 29 | N13 | 7 | 1.213165 | 103.598529 |
| 30 | N11 | 7 | 1.130717 | 104.729246 |

U agrupada = 104.729245702; U sin agrupar = 104.729245702

**Reparto final:** N09=4, N11=8, N13=8, N14=4, N15=6 | U = 104.729246 (reparto de la Parte 1: U = 104.729246)

### Verificacion de restricciones

| restriccion | valor | limite | aplica | cumple |
|---|---|---|---|---|
| |S|<=k | 5 | 5 | si | SI |
| sum c<=L | 23 | 24 | si | SI |
| sum x<=B | 30 | 30 | si | SI |
| x_i<=tope_i | 0 | 0 | si | SI |
| x_i<=restante_i | [] | [] | si | SI |
| x_i>=0 entero | 4 | 0 | si | SI |
| x_i entero (tipo) | [] | [] | si | SI |
| S subconjunto de disponibles | [] | [] | si | SI |
| S sin repetidos | [] | [] | si | SI |
| S indices validos | [] | [] | si | SI |
| sum x = unidades de la traza | 30 | 30 | si | SI |
| f incremental = f directa | 2.842170943040401e-14 | 1e-09 | si | SI |

Certificado del reparto: ok = True; certificado de la seleccion (LP): ok = True

Exacto (DP): 104.729246; coherente = True

## Verificacion global

- sum_t x_it<=R_i: SI

Suma de U = 320.610400; todo cumple = True
