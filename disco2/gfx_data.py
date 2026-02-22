# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-22

Purpose: Base64-encoded 16x16 PNG icon data for Elite Dangerous
         celestial body types used in the star system panel.
"""

from typing import Dict, Optional


# #[CONSTANTS]##########################################################################

# Star type -> icon key mappings
_STAR_TYPE_MAP: Dict[str, str] = {
    "O": "STAR_O",
    "B": "STAR_B",
    "A": "STAR_A",
    "F": "STAR_F",
    "G": "STAR_G",
    "K": "STAR_K",
    "M": "STAR_M",
    "L": "STAR_L",
    "T": "STAR_T",
    "Y": "STAR_Y",
    "TTS": "STAR_TTS",
    "AeBe": "STAR_AEBE",
    "W": "STAR_WR",
    "WN": "STAR_WR",
    "WC": "STAR_WR",
    "WNC": "STAR_WR",
    "WO": "STAR_WR",
    "C": "STAR_C",
    "CS": "STAR_C",
    "CN": "STAR_C",
    "CJ": "STAR_C",
    "CB": "STAR_C",
    "S": "STAR_S",
    "MS": "STAR_S",
    "D": "STAR_WD",
    "DA": "STAR_WD",
    "DAB": "STAR_WD",
    "DAO": "STAR_WD",
    "DAZ": "STAR_WD",
    "DAV": "STAR_WD",
    "DB": "STAR_WD",
    "DBZ": "STAR_WD",
    "DBV": "STAR_WD",
    "DCV": "STAR_WD",
    "DQ": "STAR_WD",
    "N": "NEUTRON",
    "H": "BLACKHOLE",
    "SupermassiveBlackHole": "BLACKHOLE_SM",
    "A_BlueWhiteSuperGiant": "STAR_BSG",
    "B_BlueWhiteSuperGiant": "STAR_BSG",
    "F_WhiteSuperGiant": "STAR_FSG",
    "G_YellowSuperGiant": "STAR_YSG",
    "K_OrangeGiant": "STAR_OG",
    "M_RedGiant": "STAR_RG",
    "M_RedSuperGiant": "STAR_RSG",
}

# Planet class -> icon key mappings
_PLANET_CLASS_MAP: Dict[str, str] = {
    "Metal rich body": "PLANET_METAL_RICH",
    "High metal content body": "PLANET_HMC",
    "Rocky body": "PLANET_ROCKY",
    "Icy body": "PLANET_ICY",
    "Rocky ice world": "PLANET_ROCKY_ICE",
    "Rocky ice body": "PLANET_ROCKY_ICE",
    "Earthlike body": "PLANET_EARTHLIKE",
    "Earthlike world": "PLANET_EARTHLIKE",
    "Water world": "PLANET_WATER",
    "Deep water world": "PLANET_WATER",
    "Ammonia world": "PLANET_AMMONIA",
    "Sudarsky class I gas giant": "GASSY_1",
    "Sudarsky class II gas giant": "GASSY_2",
    "Sudarsky class III gas giant": "GASSY_3",
    "Sudarsky class IV gas giant": "GASSY_4",
    "Sudarsky class V gas giant": "GASSY_5",
    "Gas giant with water based life": "GASSY_WATER_LIFE",
    "Gas giant with ammonia based life": "GASSY_AMMONIA_LIFE",
    "Water giant": "PLANET_WATER_GIANT",
    "Helium rich gas giant": "GASSY_HELIUM_RICH",
    "Helium gas giant": "GASSY_HELIUM",
}


# #[ICON DATA]##########################################################################

# fmt: off
_ICON_DATA: Dict[str, bytes] = {
    "STAR_O": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACf0lEQVR4nG2TPYiVVxCGn5lz"
        b"7v2+u3vNolslEBKQrPEHBVFIUohCGsHGgD8hdVJKJEViLNZtxEK0thHEQnCJYCxNEUixtbKL"
        b"sUtgbXTX/dG97v3OOTMp7t11Db7dwLwzw8w8wjtyAfGN6Icb3vpwAgeYOiYZwN1F5G2OvM88"
        b"ecc/DZFRT3RRzAyvIsuricUr38nS1payteqVuz6WjZ0aaKVCrCq6KSEIJvCyCFU78eyXs/y7"
        b"MYVsmCdv+wex4pAElq3hUKz53p1dJSMCWQK/lYZbGglaWLh4VmY3C0xPo3PGgaCIZY5UXa55"
        b"xoshouAGI9ugt8qMOD+6UYc2c79+w0sVEX9a+KgFbREOVl2ujUQeXTjJt198xlWBdRxbW6Gp"
        b"R/iyONcl0EuZCXfQSXfNwpg7asY5L5Rzx7lcCvHr/Tz8ZJzftY0ihPU1clXzVYGjwehfesC4"
        b"8ifaUkYkMibChDv+x2MOh8ALYPviaz73Mli4AxpxnAMoRmZHBCiGq+JAA3RnnvLT8xU+fr7K"
        b"3l5mX0m4CArY8HINABmLAKIYggHFbZD0zxJnvMDQvPkv7rhADgFPjunUMckRVmJkEeNeZxsK"
        b"pNKneMa2mC1EYr9Hg3G/JDoY8wrQabHQ9KlFuNlbZaYzSnvYzYCMk0NEBQzjoioLMfDq0imS"
        b"urucPynLGpmnEC1xfv0Nf7UqQt0l1qPEapQIvEqJn0PgoTfUb2Z5IiK++crT0+hcYLcWxkNm"
        b"zdsciW32pD6IU9y4r8pCEap2h9kLJ2QJXLbANNDlez5e+uxyo49gGgc0YtQJXvOEv6emBmT+"
        b"j8a3OnXXw57EdpQdBAzF9hrzp09LMzyFMITpPw39NB7DagSaAAAAAElFTkSuQmCC"
    ),
    "STAR_B": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAChElEQVR4nF2TPYjdVRDFfzP3"
        b"vv/72Ldvs9lC0ESC4kaTsCESxQ8MSSnYRFAj1rZiSGFhZWMVYm0TCBbCLgaiYJMmYLEKsVBW"
        b"kpSR1cbNfu/b/P/33hmLt7t55MAUwz1nZricI4zDXRDx/fbbu96a3cIBLlyQPKK4yBhHxtQC"
        b"o4fvF/1YVCaS0deAWYPHLutpyKNP3pG18Z0yPnX+rk9Zw4tBaBUntnv00xARxcisitJOwj+X"
        b"3uDh/hWyL/7uVx+04WyIrDc1Zzs9PnXneK4RlByEH5qGG9EJRVm59LYsHQxYWEDtCKdVkZw5"
        b"1x9wLde4OaIBLMPkIdhcY9GNzy3QqeCv919nVUXEyzGeRanEebU/4Fp0/rh4ho9feoarwGMH"
        b"21il6U3ypgvfhMQww6wD6u4qiSlX1OCzkijvzvF1gTj3PLdnuvxYdVERws4WudPjLSLnLVD/"
        b"9DszeucOqhW9CFMizLrjf/7NayHwHzC93fBySU8+PEbc4bQWLBcORwBzXDOO0iD0H/zLlY0h"
        b"Rzd3OZmVU6nBRVDAAMFpEMgFiwAaMDEMKFZGpLXER8Uh7eIie35xcMcRcmjhLpjuOWwjwiOD"
        b"m5OHUCDVQ0pO2IHYsNgiDndoLHMrNXStx7ICtJSVOtAR5/rmKosTAyocfHRydifHCkUwM75U"
        b"ZSUIWx+cJKm7y8Uzsh6V5QIxOZd3t/ml3SX0+8SJvULYSo/5IsDtxuks/cw9EfEDKy8soOE5"
        b"XinCTDZ2qjbnqooT9RBcKJa5pcqKGO3ugKX35mQNdxkL0wg3f/OZOnPcjFoUixEngUU6FLbv"
        b"Ndz/ai+ZT6XxCebnPaQXmNbC4VAwLZhNs/zhKWmejvT/hHU/dliVcSMAAAAASUVORK5CYII="
    ),
    "STAR_A": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACc0lEQVR4nHWTQWvUZxDGf/O+"
        b"7/+/a7LJbrIXURIjhVhtSUARakXRTyH9AL2K0GNvPXix6DcQvEYq6LE9eBG8eBEURRKLJM3F"
        b"7GY1ye7+333fmR7clVjp3IZ5npl5mHngUJiZHM6fPbPCzMLjxxb+DyOHCyJiAK/+tqUpx/Qw"
        b"0wgBtYiVJb1ej87Kiux+1WBC3tiwpnq+8Z4iVoSZGRr9PuIdqtDFqHnjn6Ul3k2GhQn5zRub"
        b"Nc+5oqBXVaw2Zvg5K6cQxBzJC3/EinvmWNrYpAG8AJCxJrf+jlURJCUut1rcHgwwM8QHSCOY"
        b"b0O3w1PghkC9dLw8fpyuExFbX+eYGaUzzrZa3I6R5wtH+Wl2mt8Fhhja2SHOznIhZ+6o0R/B"
        b"MoAzMydCsyxwGa5XFXnhKDeB0J7jL288mm7gMPzHj6TpBj864UpKVNvbtB3gpGTKjKYIy4B1"
        b"PnDee94Dcwm+jZGxXCgCprAaAjocMj+5r6WEIUQRGrs9fqkqFuKI78oa3x/sY87hAAUEIwKo"
        b"ogEgBDQbakLO+RPIBa55hTF5fG5QxURIocBcRp2IJEl88NDBeNBq4UQY7e+RY0QnZFW0LAkH"
        b"B8QUeZgiRxYX2XIAeYYdM+rA3W6Xp80m5XiiAsmMVKt9kqCZX0PJjlP2gJFMHunttp3IFSfV"
        b"GBQFt+p1LoUANl49VuwNBvwWCv5MI1rLJ3kiIvr5le/fx539gdOaaDvPgfdcrtU40+8DkFEe"
        b"irJDoBaavDjRkl0zky+cBbC1Ze1B4lRKVF7RYgqLIxCou8z+5iavr16V9JUbD8famvmVi8wV"
        b"Q+ZVUS3R5UW2RCT+17n/AnmGRAaj3xghAAAAAElFTkSuQmCC"
    ),
    "STAR_F": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACaUlEQVR4nG2TS4tcZRCGn/c7"
        b"3+lzpqcnPZPZhIB4wxlzgQSJi2QRkl/gUvwBbkVx4cK9K4n/QHBriBC32QgusomIMl5wF5hA"
        b"0J70aNvd5/J9VS7adIZo7Yp6L1BVrzhR7i5J/qx/UMLMAaSb6f8w8RmY9cCX379EYJOFRjA2"
        b"cPflwTHt9EjS9KSpTqq6Pxgz51UUS9RHytGIthWFG2ZPUKgQj6gvP3xqpjV58tspNhdXyDpG"
        b"doVq+C7OPqkRISSkO6TmC3JRgCbaunywFgAC8x8vIQn66wy3b9E3jlwUBfQJBjvQTu+T9T7K"
        b"NX35E6fOPQmSnOXBWcSA4G9Qbd+izz8Q9t+B3U/JNDhGc9RRbV0lpM9wLSjTHkBw90BejlEI"
        b"wHtYlylf+4SCSDxzDx98TTUMoILur0S1eQ3pBta1zL7bDfBNIJRDgo0Re4Bjj9+E4g9gB9Lr"
        b"5H618AwoOrJLUBgeT8f1EZM7hToKRnS/f0jRvIA1F6jiRZYLJygABginW9GyrQTKaHQygmdy"
        b"XoHK/DYAy7kTgv41AsxBiTI6yS1INxM5/In8CPevKLcD0NMsMk1va7KZUZaRdt5h6S6p3WAc"
        b"DgMA9eYEqcaKz+mm96nHg5UbBiTcE4NBwGSYfYw0IW7M4EIfVo/08jGEQ3IfafIHtLNvqYcF"
        b"9Vak2orUo4iFGWn5ETncQ1YzOP+LJF+/MrdvB97aO0druxQ+p6yuU1Tn6ReAMqS7ZE1QqNjY"
        b"PpBenLq7xHPl/vMuy2Yf9xbPRlk6PaBQY+3fjOa/Pk3mOkz/FfmyYPbKDoN4miYbVTbq4aF0"
        b"sXs+0v8AUjQ3Zql3u1IAAAAASUVORK5CYII="
    ),
    "STAR_G": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACb0lEQVR4nHWTP2jUWRDHPzPv"
        b"7W9z2ZiN2e6O+Acl8R8RNFechTl7QZsgYmNjK4qFhb2VaG8h2lxx4U5XsEohcoXNIQiKx+EV"
        b"p9HG/NMkm93fvjdjkU0wig+meLz5foY3M1/44rgjW+5/H624T0Z/PBm/lyNfPojgAP7q1C76"
        b"Y412d4AYDM9OUV1iqTUv448WvwFsiP2/qTqW9hC0QumRbQzQciG4YbYAsUrI79jV/H+jmGyK"
        b"/z03iLYmiCzR8QlqcgGTMTomqCSUPyjtHkpAdE723n+xCYAp5XU6jLiQ7DhD8SZr6ngSgkAC"
        b"hgtYKJ+CX0K0j8Je8tODBRXBeV3+iFOgHGEo3qRsPGdk+iyDp24g0gY35tslg/EXMrcwadFl"
        b"FEDdUUTrFKpku0gnZEZuX4ccaZyfIYw/pOYKEvjUTdTiMdR+JUmH9ycbCpOKxH6cOqKjkJz5"
        b"uz8TwgdgO+ndPspewx2oiGN2mGhGOw735puchAMlwgCLzSt03oxQvj1I8eEQq+IoClhvcutI"
        b"y7YOiG7kYHjO5F6SPjtDEHri9X1xwNwRSURxNJmKPElI/kjQeeBPhgpFvMuKZEpsU2xuFBpZ"
        b"TSXJmyR+YEf/rAKQdQ7PfcAdFsqn1IsCHBwDEk6iGta/YH6NKHOoLsN0V90R2d1cwpjFPJLy"
        b"ZZa7f1GLgXolsq0XwjLtfBW1GZL1sePQKxF8c5WZnlKOpP2YN9CwSsjHqYYDtDJABm8iMgde"
        b"JdZeyM7fFt2RLc4C8NnTDdbCGCl3CGZUxCkB0T60XOHtyj9y4kn6xo1bIL9PBcbXtlOJw1g2"
        b"rGKMhlmR6fJr534G1PsryM3Oc1QAAAAASUVORK5CYII="
    ),
    "STAR_K": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACdUlEQVR4nG2TP2jddRTFP+d+"
        b"v7/k9eXF0AZBBEEQUqtCwKSiDlVXV4kixX+Di4NUHDo4uThJdXVRSsGhRaGCU5cWC0XsEmyr"
        b"gzYI0cXXJm1e0ub3+37vdUj7TMSzXbjn3AvnHLELARLEeP5ioWFuEJwHfXyhAEQg6d8d/R85"
        b"vpp/lMmJKYoPkByvgVhnVG7ovZ/Xdh/VbtU4vTDDiMfINFQyEzagLULmyG+SbJKu/Mnby3/c"
        b"/0Jj8qlnHiDKItI6VYs0/i7oIF0IUYBvqJykUSI01JuXr4wFOLNkjK7PYyFqHKGvE9QceBEC"
        b"XDCd4Ha5RKNjdN5D+Spv/XTTJILRysMoJlB6mimdoHlomaM/vs6hNz5Fugvh3CotU+k52vgM"
        b"sUVmjgCLwMjMkMyo3fuUXHnl+0+oNbN47BwPPvsdTTWkxGYt9Ox5Qi/ivs3XC7PG+ReMFH28"
        b"zCCbI0pw+fPDpPQ3sJ+NlcepArFjUlIg5pE5m92BDIArCAXQIgZcPfUha789wvr1J+n+eoqS"
        b"A4UBDoig3fEw+Y6AJUfh4BU3hxDDi69RxT3yOC8EgShkBZbc9NKFQtUtiBuEvmWQjKCjzZVq"
        b"vovsJMvcqS3Vz9Kxj+mtVQOg3hkS6mH6ktvlEoM0QTgQDlEgCkmGcEIfYWlIjQ2WrnUWgfTO"
        b"8jqNr+JkTB+wVX6glxL9nOnnzL6cERu0cZxJPwfeY+XlXyRiHGXOLBl3Vw7RMUvWJuZHaPQE"
        b"2w5BRTpLMCTFJNa/oqMX1+71Zy/i5OFZ1B3EbZtiTk9BB+TaI2zE71O/3m/mnjbuETlNolvY"
        b"T7EDtMWx5ExvrerVa+1/K/0P/L0vVOXAD5cAAAAASUVORK5CYII="
    ),
    "STAR_M": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACTUlEQVR4nHWTOWiVURCFv5l7"
        b"//899WEwqQxxwUjiBgGXQgtjbWUTglprKYqFRWqtJFpbCEEIqCgoWKUKFqkVd22SPAUxxogL"
        b"yfvvnbHISzSK081yzhmYM/BHOMia/OyBwgeJPkj834z82RBwAB/eth2xDRAahGRkcaIvYPpZ"
        b"xme+/EOwAvahHR1I6qXUArNI0AZVEoIYmXlUamR5z+3p6RUxWQWf3rmR3DpIYAHnIGJnkNCP"
        b"uYAnRO+RbAw04HlO7jSfrRIwhCJbB4gI5keJPorWnFy1hRRqCotpCvfzCHWCPefWh3kVcLS3"
        b"G3IJ7KfwUbp6njD27iTHz15FZBF3YzG3KMNhkGuY/CQVfQDqoBRLHUhQLJ9Da5nrU1fIOXJq"
        b"ZIK9gw+hUkQCLUsU4Qjqx1Bf4uTmLmUQJbOeIB1o6CNVzvjlQ4TwCdjEh7e7QMHbF1MclwFc"
        b"DJPOuFrM2VFtgTV4dOMis2+20Hy9l/nZfVA4uALWvlwLAFNbJnA13A08gy4PPZ0YBqUN/m0e"
        b"xxFJqDhZTWWShNpXgnwG7lMLClRImSHaKtgxlEiVW3h+gFfrCDNNBSCEOaCOc5PFNEWpJe6A"
        b"G5CARBAFMcxHQObI+o27VOogMja9ANrELGJ2gZY9Jkqg1EipkUIj+DeqfAl8gkyd/tmXsrLe"
        b"bzP17CbELjz/IHAU1T0kA5GM5wdQzmGpRpBnMj7zpe3iteEnurtoxH6WWCKIocueR6hT5e98"
        b"bL6SSdI/37iGZIhA3LwJq3dilVGoUTWacvdF6+/P/QVIOxRoUnZWPgAAAABJRU5ErkJggg=="
    ),
    "STAR_L": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACsUlEQVR4nG1TTWhdZRA9Z77v"
        b"vnvz3oshDUIRBIuQWlsImFS0i6rgyq1EkeLfwo0Libgo2JWbrqQ/y26UUnDRYqGFrrppsVDE"
        b"boJN04X2IUQ3vjYvzUvae79vZlykeaTFsxtmzswwcw7xNAjAt4Mzsyimu/BrAL67joytJLmj"
        b"hv9H/nGmfKlsWSdb7JIwUzhhg2Gu7n/5+9rqsxNHXc/PTk4MUb8c4YXCY0uk22QlBUbTB0Fi"
        b"mbL//dli/df2Ftwmn3sdz3ku50gbKIu5wuwLUPYmBwnPAH5W+NmCHpzW/+RWuj1qcGEeMrzX"
        b"nhFPVI+H27QTGiu33JBwGAXjgXiY/WbBZiFZrBiLpU9/W38gBHzYq16ge4uhfK1DO1Hs3rN4"
        b"5NfBR/s+XvielMdw2Fr2phP4ZuOtk0TejEjTDkAckIgwESSKpvxVjqW+f2X5uKrGuYXjV59/"
        b"493LhdZCMmyo50p4yBnfNtP6p1lMybW3IMGtbVknKDLtOfmtU98eDCH8C2Byvbf8ijKAAOFA"
        b"IJzgDAW2kVq7IgAY4U51IDSEd5fOnf5m9Y+lFwf3lvenf3oHciyd7gLAntytAQAGWgQACTQ6"
        b"DAY1EYOD/RtXPlQGPCGP9OKAE8yRcAkweec6slLX4OG+0y92A8WB1MQxVSlsB9mCID5Sb9Ty"
        b"pYQ4Nr5ZrwgA6KO677RK6D88zH6zG9hyM8Dd4Mhw5EAIQXPaMQnWV8/r83eQxAF+vohBYVgx"
        b"eBQ2X29m/6UKDO3I2I6MY5GRwHrjerQ0vQqLVe+9tEzAR1K+MA953OvsS9CpyLwhFg8X5Ku1"
        b"AQ4qmS85Qj+4l9Iubx+5sbaKLRU/jbMHx6eY0l4TqbMkqwhPAKLGykWGf3Y27m4781k3jnAe"
        b"CGm2O5ml2dVkmgTY+Ga98sGdrffttPR/LKhuo4L2fvgAAAAASUVORK5CYII="
    ),
    "STAR_T": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACg0lEQVR4nHWTPYidVRCGn5lz"
        b"vu9ezcUl2Soh/pBIVo0Q0FhokRVLK5slRGtTikHQIrUpRGJqC2ERFjQoREi1VbDYWomr0YDs"
        b"7jUgbjYbomG/+50zr8X+kPgz1cww7wwz877wsNmDwdkXaWYhz0L+vxr7hy+A008OnrLo9pHy"
        b"KBWiGspKm+Hd7YVV7vxXAwM0d4QpK83R1tVEkJNr1BcsGVGxDTcG1dJvX6x0K7vDbBf81tM8"
        b"VifpZMI3hZ+0KG9b8pkQhijm+qoE87iSqq9/Oe6v7zWYA7cnmhMZLKRTWfWiD4aqfW9I4M7A"
        b"YauwJOldg2GK8sPnt9hwQH50eIiqFvyFRnFx+vCR7+Zv3j/z+tlzH5vlLYnYqkzaxMuYfRLG"
        b"/dLkYwAOeNPVKUvZo5Z3fDCsl5ZuXqi15jfPf7R4fPa1b+h7N/M0CUqTeMXFqy7rzhxk2mfB"
        b"K3o0WUx5smOl77Xw4fsvpZT+APbf+uXGM7gjZDsTJeOEjAhrD+TdZK1V7j4hYnT100vvrf28"
        b"/Pj4xvLxjbVfn6dpheRA7NxtAhBukQHkFpICUXEPwL5fvHoaN3bAe3wRyMyKG6pO+DUoHn43"
        b"md8GfT1IONBbO6jkJnbBgnDIfWWiGlfU65G02o0dIKVuHTQUfLZVWGqdVgqQAihASYZjREjn"
        b"MVuvbvcuQ++Aza+wiedxhHKEzk2Cb7ORWie3Tm6cjLjXV32AbLHCcGat/xHY222bTIebZ1PW"
        b"tCp/JTjlznMlwMyqalyhtfUoDJLtu76wevcOYA8pC+CNQ0yPcp7psC4Z4Xuc17Cv9ufv4/6n"
        b"a9tr/VuauzYHKR9kfwzbA9FbNE70o258eXn7fQ8q9293PjvTa85F9gAAAABJRU5ErkJggg=="
    ),
    "STAR_Y": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAClUlEQVR4nG2Tz4vVZRTGn+ec"
        b"93vnjt663JmFpITixGg/QEhNKnBE/RcGaxu0CqRoEeQycBW2ciu0C6TANi1E5GY0tIxsVPLX"
        b"6C0kx5m5TFnz/b7veVyMczHz7B7O+ZzDOZyH+G8QgDbE3r2oOp113e8jP6uGz4IPbO/uSMk2"
        b"s7BTyCChis1KafjghzvD5acnjuCjO3vdNcaUzCsUJRIdASQZJbhkiLGmxO8/LQwXNoZxA37j"
        b"pYnnPbgvMa8Ito+R36fZrgAIKAP2dQS+pMlDtjh3c/nyqMEsYHenunsE0AMHneWUV23lXBMC"
        b"SENyoMmao/zDrGhvqsuvF/5YXTIAujfV2+rZW5XZ68Zyasu2HT9fvHr/3XfeO/45jf8Kiiar"
        b"Ts43g/kLmj/8ZzxNA4ABsCx0Lcki5+OpGitnv//lZCklffDpZ+f3v33422hqo9GbouzOt5z5"
        b"UDSxNjPdmbSZGZjETSF0zWw650anT57Y7+73AfRuX7+2m+ajgxuokPYYEaXhRFrPUKQkoKbU"
        b"+erM6Y9vXb/y4q3frr16b3D7Na9akmQAAgAJ1AKQjZEAwI1BMiQV0kIAf7zw3THzBFuHn/wX"
        b"gcwklQxh/T6yr9VD1eUBAt8kp0FoUqtd6CnwGBYQRqQmog7ZOcjGl6rhwAAAzsWcrA36mSZr"
        b"LjlbEYJCISFLyAYYiUDwRIiLSFqdn0djANhfGK4wNMglEsI/yhGXktErZ6qcKTkTgdWS8QnB"
        b"81S0j95YvgJgtBtnARvs7L0s06RF/G3kQQNfCQVAlpCdC3HREGNWdPmxJ/jkcQAAR7Y+N/lw"
        b"PO1yxFrJCI5+3tvh+qt1c/lqHyNn4n8NAGAW8D+nO73ScCIbIxnjhWo4ODuP+mnnPgIF6lbU"
        b"TE7FuwAAAABJRU5ErkJggg=="
    ),
    "STAR_TTS": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACdklEQVR4nG2Tv2vVWRDFPzP3"
        b"fr/vaV4MSRBREATBuBtBEBUUjAasZAubIGqtpSgWFttvJbp/wUIQApuwQgRtsrCKhY2N4rJa"
        b"WMhGQYz5QXz68v3eO2PxzDOKtxvumTPDOXOEDc8dEcF79eOLBasvHEDGH6QfYaQHBhG6H/7P"
        b"mV1E6aOmhQbDs0Ncpm3v5ZeppY1DZSOrz00MILKbsixIFmmEFlUtaDAsLxK0Qc6vOfHnq/Ut"
        b"pNd87/wWGvkgMSxT+UGacgFkhMoEIaHyFylN4gSiL8j49LMeATMTypDsR6OQbYz+eIM1dSwL"
        b"AcjAQANWOo9QvwzSpAr/cvLWoorgbNMdBEqEA/QXN5DhJ4xNnmXnqeuIdMCNpU5FX3mEmpuY"
        b"faRIewDUHcWKAVQUs0skzRz+/Tdyjuw+N0ff6B2aKCKBD1Vic3EU9ASia9w/O6zcP65o3oyH"
        b"AUT34Ml5OXWIEN4Bg1Rv9tI1sCtbVMd9P+ZGsKHY9VAdz45rhdPi1d2rrP6/k/b8KLq4jwpH"
        b"UMC+OFcBkM26BMENc8PJ2BdQ5+kZHPiEI1/vBXcHSUR1yKYy/iCRdAUN74HbbGkoUPNJMjXW"
        b"a3Y3Co206wr3WZJvYjDMa5c2LFDTRPwPVjqP6C9L3MExnISTKIIiGNivRBaIeZXRmVrdERmf"
        b"XMaZJ1nE7Qrt6iGbYqC/jLTKSF8RgVWq+hqROVJu8vfIfyJ475SZmVC2yk94GEa8TQhjFPoz"
        b"nQQuGfdZIgu4NQjhmRybWnJHvoqzrtHc6WHK1gh5bY0crCsWgDSh/gBvn68n85s0fkMyPRHY"
        b"GgcJNkQ2IxXG9npe9s1U30f6M/WSLpg1C6LyAAAAAElFTkSuQmCC"
    ),
    "STAR_AEBE": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACfUlEQVR4nHWTzWucVRTGf+fe"
        b"+06mM5kZkhBEsVitpLUNLUhbUDB0wKV78Q9wK4oLF+5dSf0PBLcNCnXhJkIKLrrpRqimFrso"
        b"xEUxn0wmmXnfe8/jImmNFM/ugfPBw3l+cKok2Wl9/76qdSmtryv9X8+/QjLMBLC+oXMp0W1q"
        b"ZkPEJURib3zE9gdXbPeFBZLMzLT2WAObcr4VqbJIMy1m6xoLAffCTjRmivjr5kWe2Mkxezb8"
        b"0yP1Z5xrKbJXT7nW7vAx4kI9xSyQQ+T77HwnJyaxNbxkD54vWIUwv8HVYFgprPT63JpOkAuL"
        b"EUqGwTzs73AvGJ8C7brLb++/yk4wM730J6/ERMvE270+t6zw68obfHR2jq8NJoDvblN3e7zT"
        b"ZL5x57A6YglBkBS8YRAKwY1Pck25cY6vCqTzi6x1Ez+2OwSDeDAid7q8S+CmNUzv/sFCuAsh"
        b"RDoyBmYsCfT4Kddj5G9grs5czA0ndiElJOeqRzw68+n4C0ggiVow+2SHz0c1Z8dTLoeK5foQ"
        b"mREABwyjBiiOJ4CYcHdcheJ+3DSBDxXgaIwsnORFIEdAThUCPAzNchb7IbCN8UN/QMBojg4o"
        b"TY0/G5bjVYs0HlOrcCdPODO3xGYAILHVQNvg2/1d7vX6tHR80AVZIlctgh1b+DIltlLF6DI0"
        b"QZINX7c9BTazSDI+G4/45UyH2OuRZnukbo9EYFRP+SIZaznT/vlNNsxMz6O8ukpYXOYtwYIZ"
        b"45hYqVpcmhyCoMi5kxJbgpnY5sF7r9muJPsPWQBrv2uhZVwoMC2Op4ROqGmTOeApD4dDyy/S"
        b"eKpu31ZcvMJcdOaL47nCX15ic9msPg0fwD+ESD0VklaCuQAAAABJRU5ErkJggg=="
    ),
    "STAR_WR": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACeElEQVR4nG2TwWtUVxTGf+fc"
        b"O2/eS2LDmFUtESGgthYEq5S60G76J4wi3doUWlqVIiIuYjbahViKi+BGEJehgi7rptKFGzdC"
        b"RDel2Ca66EQTHJ3kvXfPcTHOMBW/1blwvnMP5/s+YRSOIPjgOetXGx/y1P8A7sp83e9xQWTY"
        b"I+8jf+sXdySa40qacDDBPBHXMsrVBTn7YvRPGZ066z9PgsxEtJHwKDQmjEoAg/hcoAmycpWT"
        b"TwZbyID8tf/6QUG5XwlrUO0Xmt8AuxK1ALWgvzlcd1Jw6FyT00vDAW0WtcXfe40gTjoUKS73"
        b"104CChhNxtmgey8gJx3Le+QPb/DDc0XEx/lnm+FZQPZFisstigcLnDj2FZ9dUthwsA26ZcbY"
        b"FzXpF7DXBb2dADrnc6r4ZIOoNelHxdNFjl9IpNjm8J3dTN8WggqEkl7dID/oyJcQN2e5NKWA"
        b"NtAxxycF3ZkwX+TugUD4D2g9Y3U3GA4CjhLckb2GmMHWCGCYC+5A6TDxO/d/esrq9AqdPWv0"
        b"PnWSg/SP0VeufKu8xUEhuIEkcAPkIf8edQz65KFfvC9brQQvcdN5ma8dWQ/oqsDNJmMKVFAn"
        b"MBuQHUwJsWKjVNKtRFVsZ31ZAWq0Y1gucG2T7r2MIvO3JKAG6kBQEFP8HMQOyMt5zleKu1yX"
        b"U2sVstx3n5+q6P0ZyUJOETOKmJFHQV7WlGcSjTsVln/E+iNEfGjlNos6xZOPEzol1K8gO6To"
        b"J4kKh+SkWxA7Qt1ssGVpQb57gY8cZ4Dv/cpUyeYuh02jMiX3jIqSkBvW/Yvu42Ey/5fGEbS9"
        b"HVp83jLY6ohllNZhZnlRjpTvJvcNEcwtAnKUnXcAAAAASUVORK5CYII="
    ),
    "STAR_C": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACu0lEQVR4nHVTz29UZRQ9937f"
        b"e/Og0xmmQwhFKAQIKJiQKC7UiPIXuELjHyAbo6IuWLBoutCVYiAhJC5M3Go0qdsmunDRjRsT"
        b"/FU1pmVoTJiW2inTee999x4XtlolnN3Nvefc3B8H2AECsjP+9uKTGacRv55GfFiN7EwIQAD4"
        b"/c3DRwrxscTQDExeq7CouDairhy+uXTvAYFt8urlo+3NjXTMo2YmHsdVm/frJAHiybEaM2ko"
        b"5c7+a4uL282EhIiAC68fb42H6qwDa+44Oxb8VSKcHBklkElUPx+Zf6LUwGD9qeu9W/8I4CXo"
        b"8r6pMylA4Dw3kfPqEA3SaolC1FR0C8XKZppH4CU6Ck/+/SM3lldVBLyz99gBV8uj4IlOzquj"
        b"1sHvuh/8+sru8xffh8iIpPeHVrUa4elUy4e1yDDG7AQAKKehISvbOYLC7I1SGrZ3ev49mMXx"
        b"F6/M8fjzXza1VqqE9ZGnZh6eyYwvmLBcfnuyqwAUAbtNpS0aTsBqDmbffSqEcBdAh3d/ebSi"
        b"AoQQQBZAUTlDirOUiQgANDDRGEQrgTfXv/ronWp54ZD98fPpxvrtxzeYUUEF4Ft7qyCAUz0C"
        b"QAZ1gi6kGdUFkHxh7uWKii3y9rnhBAFJmQpHVFeZQfLkf4rIChRfdIqgQtQD5lYy+jbZCc8D"
        b"4kZllcFmmepdU/uWegoAeRb6dBQkPl7ZTPPtQnOQAOkgEonUCKICcQevxCB9Bh1gBrWSkM61"
        b"xTVx7bl4TOJvDUr/ZixK2FNobBUaWw2NAg6GtV0mOFeXKPa3b/8o+Hc2+ewC9LnJg4/VjF0G"
        b"u7+LOJdnempYO0Axg83S835AaoyZ3Npzc+nelgX+i95rB7rQeNIEpVM8079/no6CYhu/dXo/"
        b"nZ9BesCNO/HpBYRnD012WBYTztqZq0+1mz2Z+aH6v3P/At3kfXzWWf9wAAAAAElFTkSuQmCC"
    ),
    "STAR_S": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACzklEQVR4nG2TTWhdVRSF19rn"
        b"3Pvy0pukSQalSqT+0FZbKrWt/xqlHTl/qGPRiSAUoS04aIsgEfzBgQMngjNpUKiDTjrQ0mIM"
        b"1IFQ1JFViRJqmqa85uW9e8/Zy0GTUoNrtmEv2LC/j7grAkhAG/PlNw4U3e2VAODF0xfS/+3w"
        b"rj4BCATmjj2xwxS3eGYViux1ptqhWOkhX39u5tINbCpBAkno8vEjY7UPHqSrEBGHS1a9WrRI"
        b"Tzkvm6zF0Pz15Mz8H+TtK7hR/uHk46Poh4PR48og6OBw5OsSdw2y04BEw1d141/IGCz50jMf"
        b"zl0BAAOAM51O8J49BPrNPvL0SMHPEsKB5D5SGiqQW8eGitditPeDrBcjJuZPHJ4UQCOhHVOL"
        b"9xhDKRaPjQ7ZR6q2/bT/3W9f3fbsKx+A7MPly6tNPdKKT5H+cePsAWs7IcB0EtYwjRnMkP2t"
        b"BjHvOzb7HnKO97305vn2/Ye+aQc3kqG71qThMjwdGV4I2Qc/npqetO8wbWVLw4CPkbZTOenP"
        b"c58eCiH8A2C8Xvp9dyOu/weIwQTzR7PM8yBPRACQU8kpi6oJVn9f/PLt3uLVqbVrV/dYd3Fv"
        b"7UGkDIIDoMCaEDKSRwAICO6gA8rZ6YDY/Pb9y3LDmkykuA4RJIhAKgJFRLfbhIWbiLoO4eut"
        b"W6JBaHo55kZ0rrPikhfB4uqgqVP2s7XQHm4tLxgA2BqWQkpDAj5f7jVzo+1YCg5IDilJSmUw"
        b"I+guvGP0JQLdPad+bkwC939yYcXEBSBF1Th6q58utosYqnYRq3YRq1aMJLv9lI/DeF7k0Ln2"
        b"kV9I6A7Ks7Mdu3d+4WGaJh222irt+dLskV7jIJBT9rNGX/JgrVHZlX0zl26si/XfzJ84PJm8"
        b"t8tzGJiyR6MaANE4lLPfqqvy1w0zN9t4J2c6nfDA1LXxXOaJjOS5H318bPvC3tOz9Wal/wUc"
        b"K3OflytrowAAAABJRU5ErkJggg=="
    ),
    "STAR_RG": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAC4klEQVR4nE2TS2jdVRDGfzPn"
        b"3HtbkpuYNFhUNBsfrdU0RhJLKcQXLly0FE3sXopgpSDBhSCGgsSFQnUj+IBAl7fFSlHbUGIq"
        b"KBS16SMY2k1JgrRqa2JSk3vv//zPGRd59M6sZvi+WXzzfdBQFXCN89e95S0nd7be831fe8v6"
        b"bqIf34iRRvIgxGHQp3a2vKvKIxiPAZlgISGTKcax/VPL4wYiYBsHbBiVI6RTXc17nHOHC2rL"
        b"HV4vPt7qr1ezVArR/NRy7AmwrZ74be+lpQ/WuCaVAdzgceI3XeVnnMp39xbce333bb5BqL9D"
        b"0i4ww8hxOkouJ07/Uz0aks3tu3TnwDCoVAZwzbPtTSmEr7Z4mdjVXqqicRQtQsgBA1EoCtTj"
        b"T6g7NHar+lE9ydH6w0tndfA4MQvh9YJIbdf9zX8gcZSOzst8e/MAr775MSo1zBK1lFHQPaT0"
        b"aV/ZjagxsnAd1Yl+NinS3VH0v7JSex8tRY5NjhCj5+CRs/Q8f4qUKSKOYDlOnm0r+KdV7OpW"
        b"yi/p8nzrZjEe3dEssyBPpjzAl8O9OHcLaGP22jbE3f2YYjjp9KJzJHvRB8UchGpuhVJJa4q1"
        b"cuKzIWauPsjMtR38PfMEWjQwBdLaoRwxj0nVB6/mY8xCNA9EkFXQL2deQxxr5A2/YKtthiBS"
        b"14ELC0sJJqeWYw8ioxRFMQJaiohPG2QjoXhiqtdzOxcSu7Na/rkKGCpnAmwnaYV6+pmiFDET"
        b"sATkQI5DV60nb125k3ci/A4r8zrRj983ufhDPXH+9O3qJ6CHyG0cL0pBPQXxePEISyIcPL8Q"
        b"0l9ZHDJtOjw4TSYGcq4fB51+aXH+2CanLb3lwodtJbop6gMEU8zIg/148b/40J9ZfJuob+yd"
        b"WhyvDODWxRHWwnGyu/yyE0YcTBdF55KYt4gE2G2k6WhuaP/lxX/XA3VX3YYa69raVGPlOVN5"
        b"QcVWMMmCK37xyoXbNwHW8wPwPzk7VA2byPwjAAAAAElFTkSuQmCC"
    ),
    "STAR_RSG": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAADA0lEQVR4nE2TX4iUZRTGn3Pe"
        b"d75vnN1xGlcx+rebaGlmiBKFSFskXUi3bt4oLCV7YYixdFFEu0JMFwXqpWINrndjEEQLhqxb"
        b"YFAUShfuLmWzuojBbrnOrrsz3/t97/t0sa7MgXNxDud5Ls45P6AtaoBpr88/ga5qNx67sBlr"
        b"V3vjvbDtM9Iu7gP80BC0ZyT/kWjYAuJ5ARyI1CuvBeoP79WTMQIiAB8ZcAgqJxDOb8rvVfBY"
        b"TrlUMub6jg6pL5Jx5mmnmtyVEVtd4O+H6+6zYUCGAUrtAEzfRfiveuwrOdXRrpx8sr8ruvsg"
        b"yT50kJcSgIbMCkarSQjfXGr4k6mXmf7p5OAQoFI7AJNcRwdDfK5sMf5ayTSt99Ulm0fIHCyI"
        b"VBQbrOBexqslK0e//Tf9wkFO5v9OLmvfRXjvo3etsvX2huiO8b66/Pizf6z79f7BwqHjX0K0"
        b"RSLMpnSdRvb+l4bTLxS1EojK/G6oVruRF8HOdZH8NrvkPm3lYr9+dLIC723xeOUyX933XadP"
        b"lCKmkTErqLy+3pjdKpyK5qO3NCLWEHhuW0FvezU7Qppi8dTHLxtj5gCUOT251YkBACGBSISd"
        b"wu5IZUYo+6wTUIB02SNXUrSULC1cOD3obt542tcnt8d3p198YGMqqQACAAlARsJS0LTOgDHh"
        b"Ek+rAu9FgxASXR19x4nBQ/HKuVccGACu/IIkOlDHApTX/mpyV0Gl2mVEBUgX7RqfaC6sigMQ"
        b"IoVd9CFZCPgxDdxD3zqjAKgMl7KAbYGszWX8uWwlYggCMoDISGSxQAWCopX3J5d9N4Abtzpw"
        b"T8d7YQ/X/ZVm4C/fN/ypok2PLnmOFY1o2YotPUwFFiLlkSsNH2YdB1tNd+zEBJwQkOFemJ5b"
        b"sGLikVi5dnteP38qLzvLRp9seGoAMO/505/N8Myc4wceMtBfT8ZqgFmFSWRlMfh6U7TfQCoi"
        b"nLAqM0JYApIG7hHBhM/cYP9t3F8F6hGN7TGyER1pIXrDQN4UwTIhLolaZwem8E87uQDwP4UA"
        b"h4gyjzpsAAAAAElFTkSuQmCC"
    ),
    "STAR_BSG": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAADJklEQVR4nE1SS2icZRQ99/u+"
        b"mfnnaYbGB74aBW2TqtSmjaF0YbG4cNFSyowFlyIuoikSBEOLfwdkVCrksVOEgMsZsVLQGkuc"
        b"FipEWhtsaRHEiLHRam06TDL55/9e10VIzNndyznnHg4X2IRSqSY3z0PVL7YcC093vTnxdWF9"
        b"F4YNtZlDm8X1etmFYSiaqWdHQeIJAraBoMFkPPsrYD89efzwDDMTEfGGQRiyqFTID39wZp8S"
        b"clipRDub757r2dY3316NUlYbtfjbtV3Omu02ji+PjR587+RJUKUCpvXLx6pfPiek/KpQvO/E"
        b"7v0Df7ZbeNtZPGM1mARskMGUdfj8x8bZMWPNwuTooaNhGAoqlWrygb5cNpH2nxaKWxp9/YMR"
        b"S0yZDuA9ICTgLZAvAitNXCzkMXTx2+lTVsdjN+fic6JeLzuZ1K8KlegMHBi8CYkp6fDTK4M4"
        b"2vsgPgLQYcA370AHOexrtjDR0zdQZSGqxeJdIcKwEYDEzlxX96V/buFdo+GO9KPqHNTuHpy7"
        b"N40ziTQEEWR7GTYZ4PlcodhPQvycefz+F0UctNNM9OTDj+34HR5PO+9xeR57pMRtAMVlje3O"
        b"AAQQGFAJcCqNrVKpBTAOqKhjGIE02kQJlUx1BIl7ri9i5G6ER5pt7DACT1kNJoIA4LFmZAEo"
        b"AJEK0oZjVtpqoygL5/0a6d8OXnYM2AhM9P+/sAezBzMzgRGLD98ptTz7K4u/XtsVZDCV74Jg"
        b"wOgIzhn4DTHDSwUVtRGvtuPzTpu9OtYfC4BYEL5xzvSSR215Cd/nCkjCg3gtsgVgZQJCECOb"
        b"wxt//HJ1K4Drt4ElEYYNNT566Dsdx7M/XDg7ns1gKI4wk8pA5AtQ2TxUJgclBFoySa9dnZ31"
        b"zTt/j6x2eLheKWsCmMLwvASgmkHrs2QyKPT07nm/q7u4M1fAQ50VCO+BlZa9sDg/92hz6dZb"
        b"3uH1yeMHZ0qlmlwvhwAwAAxXT78khKwS5I1EMrng4RUxk7FmL5hvcORGJiqHmwATQLzR7maM"
        b"nJrOGtPZL4hfIBKr7KHhzSfjJ478BQClWk3Wy2UHAP8BL9p+yx4bG/4AAAAASUVORK5CYII="
    ),
    "STAR_FSG": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAADOUlEQVR4nE1TW2hcVRRd+5xz"
        b"5z4mb9MIFVuoqOOrTasilKQqBj/8K2Wu7XeRflQKEqMIxUlAIpJC7KciDKRQykQKCQhqiTMF"
        b"hYBSsZCSn5omlNpgSOx0Hvece+7ZfoSErL+92WtvWGttYA8qlaLcW1+/PvlEuTzdc+XK5a6d"
        b"XrVaUntnaC85jmcz5pKYnc1/JoR4lpmfB4RhRgpkt7KMfzpz5tMFZiYi4t0FzCVBNOEqlUtD"
        b"SokLnuc1+/o6/jxy5MW/6/W6n6ZGLS2tHEvTrJAk+o84/uSL8fESjY9PMO1cvnp16g3PEz8M"
        b"DPRdPHHizQdAY8wYe9haw1IK6/tRGbDfz83Vpo1J1+J47HSpVBJUqRSl1kP5MLTfDQz0VIeH"
        b"X2sDqqx1G4CDlBJpahGGfdB661ff7zo/P//zlNbpNLB4Q8TxbBYEyVnP85Lh4ZH7zqlykti/"
        b"lBo8TfTkJeeQMMM1mxvG9zuGtH50+ejRwqQQmDx0aESIarUcAGJw377u37Ve/9xanQXB4Ukp"
        b"oXK5AzesDeejKBQAyVbrsVUqeKu/v/tVIlpeXa2/K5rNdshMzxUKz6xa615hdrB27XVA/gug"
        b"VwhTsDYFAGJmSOlxGEYHPU+tOYcRlaaaAaRJ0vZ8vzORkrq1fjCaZa2nnWu/FIbi5UbDsBAk"
        b"mOG2nXMWYAVwW6VpxEDDJIlRvb2UWescAPL99P0sYzQabRaCdvPinGMhHG9nAVoUi+fqQHZr"
        b"eXnlWBBE5SDoEQDSZrOVJUnqdsjOOed5ntK6qev1xzVj7HHn8I0gAgP0Y5raFwBbSZLN3/L5"
        b"7hyzIwAOgGVmm8vlBBEhDDs+vH377kEhsAQ0N0W1WlJxPPZLkujFubmbXwdBdN6Y1kIU5UU+"
        b"36WiqFPl852KSNQ9z/ugVlt06+uboxsbnRfieMIQM6hWK8l796CiqGMmDP2uwcHCl/v39w9K"
        b"2f0U0BCAw9bWo5tLSysHHj7c/Ajgc8XixwuVSlHuiENEYGbg2rWv3pNSTgoh7vi+WnOOFTOR"
        b"MeY4Ed2Rsj568uTEf8zbnF1192JmZiofhu5tQLzDjBZARsrk21OnLv6z/bkVGcdxBgD/A2WQ"
        b"oXP5g8iqAAAAAElFTkSuQmCC"
    ),
    "STAR_YSG": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAADGUlEQVR4nE2TTWhcZRSGn/Pd"
        b"7+ZnMvlrQ7MQ24V/SaoxtqaWEohicOGipciM2Yt0ESlIjCIUh4BEJIXYhQtFCLiSGbFS0BpL"
        b"mhRUAmpLW0yz0dQgNfUnsdNkZu797v2Oi/4wL5zFeTnnLB7eA3Uq5gjq+y+menaennmy4+tT"
        b"D7fd8xYKw7Z+RuqX8yXSQqFgnmopvm0Mj6DyGIZYwPnUX/Qqc0ffujavioig9w9ooWBkctKf"
        b"Odk3FBiOh6HZ7sraS3192d+qZdfo4tReXa3sc6n0RFH60+E3V96lgDCJSjGXC/KlUvrldO8z"
        b"gZGvdu2wJw4M77rBVjRBIv3EXjEkZOwsCZ+fXfxrxjm/dmRiZbRQwEgxlwuyQ5dafNLwyc4O"
        b"u3Dw6c4q1s9SteAdBEAisCOETfcdbeHY3Lfr05FjJlpaPmfypVIa1+wrYUjt4Ej3H1g/S9J9"
        b"mYHzo3SPngSpgXr+iWOywRC34lMHejJTBqY2R/YbszA73GSMDHS12x+5WX2HKEjpL01Batk9"
        b"do7mwTM0e4NIwG2X0GSe7Wxv2m9EVrrL0Qtmu7rRLCKP7n0o+zueJ7xPYO3DQYLgb6CT+HoP"
        b"Tu4AVyA0SibYYy1rkI5YFxkNSF21moaNraZmhHZufDZOZfVBqqt7MeuPEweKqAE8IHgSFItS"
        b"tS5j1W652MWpRcIULx5UcD+8jBqoGkX0fl7wqnivqghIZHLHfi771F+8ulrZRyaYpSM0gKNi"
        b"U5x45G7YvHpCY9lOo+h2sugSPRTDR0ZAEfONS+gl8UU23Pe02wa8F1APmqCa0GCMikDWvnbl"
        b"18oe4Be22TALhWF7ZGL5fBTp0tkL/35Axo5RSedpsYa20NJ6t4yUJZRXl5Y2/c2NeFxbN4/n"
        b"J5djUZDFwnAA12052/JpUyNtgz1t73V2NQzQbh9gKzV4T3LLXbi0Wt29vhG/jnLs8BvX5os5"
        b"gntwBO48x+n3e18MAqYCY5YbLGtesSqIi/WQCstpORw/Onn5PwURqKNbp7np/paaj59TI88b"
        b"pIIQu5r/+KUTK38CFIsE+TwpwP/CyW880pv/ZwAAAABJRU5ErkJggg=="
    ),
    "STAR_OG": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAADBUlEQVR4nE2TUWjVdRTHP+f3"
        b"+/3v7t1duqVkbq29ZJlW2IYmy4ei6KEHRWLLh2KIVKAlxCgIopsQCyqwHhvDUY9bZAhlQ9YW"
        b"JAimVqsVFCPHvDO00uu2e+//9//9Tg82ud+3czjfczjfc77QgLE+bGP8+fPt644PdLV+9co9"
        b"a1ZzUyVcY400kvvHCaUS5uGF9jeMyCZE7gNNRcVH1fNRdWLvsfKkKiKC3mqgJYwcIZ54ceMu"
        b"iz2cWJbXN7sLWzrzc9Vq1uQzdTOLabdX3VxP4/e7R8rv8DbCEVRWJ3+xv+MR6+TLO4ry5o6e"
        b"1jJL/jWiPERQBc3I21FS/9nJn6tHfabze0Yu7SuVMDLWh23J3V6MxeaRdS12auemYhUTR8kc"
        b"hAyMQhS4zcGN7DsK7tDEuWvv1z1H65WFU6Z/nJDmCwcSS21nz9oFTBylqf1HDs7so3v/B2Bq"
        b"QOS6TynYXaxkH+3ozA8Zo0P/tvUYMzXQlTdGtq0vurNcrb1FSAIDk0OE4Hj09VNs7D2Bywxi"
        b"LCshI2cea2txPUb4bQNXnjLLXgtCvHfrnU0XUfNgDCmcfm871l4B2rg+t5lo/hdcwYmSN13O"
        b"2nk0Pul8ImoRX/UhaUpczYis5dzoIFd/7+TvP7ZSW3iALFFEDRABIWoG6lCqzjdZdZqlPlOH"
        b"aEBNBBXK088SDIREEb31LygKqKoKUDd9w3OVGDk/czntJm9GabEG1OOTQLSxgRyxxlEN9fqy"
        b"n/aB3tTbj42AInztg95PkDEq2WmaXe7m7WIEzUAzrBgVgYK8/FM57QL9hZXiP2aqhNszcumb"
        b"eqpnTv5Q+ZBcOEQtTJKzhqJzNDtHwTqEirj4wplfV+JfN8KgSjzcPz6bioJMl7D82eUqSfZp"
        b"PjFrtt9l321rLWyjKB3U1RCVbCn79sJievflpfAqmb60+1h5cqwPu7qfwE1zHD/Q8bQVGbKi"
        b"szkn8xFxqio+0Kuqs8G7wb2fXLymIAIN6jZg4rkNxVrePq5qnjCGFZTUGzP8zPD8YqNzAf4D"
        b"aJNyQBIfXhsAAAAASUVORK5CYII="
    ),
    "STAR_WD": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAABhUlEQVR4nKWTvW4UMRSFv2uv"
        b"x7MTsj8JiRQJ8QKIl4hERx0KhESLxAvRUVBRIXpEShAg8QgUNAGxYTbZZNZj+1LAkuxPVhHc"
        b"zr73fD7HluVrrdsnAd9VlH8ok/5DDGB0jVgEEUHWAq5sGEwRidOWdga7NsAabLJMTgKbt7cY"
        b"xkRqI9GY5fmlDWuwR9sceeX+3i7vQuLjsOJFWZFswXTazGvmFwYTLae3ag42PM+t5aY1bA56"
        b"3CuUl8niB1uky3H+AkQQ52lLGBrlmXPYriNVJdoGwk6f/TLw9PsGI2uwKx1kJXcsPmdKIP3p"
        b"i+8gQAb6dw7JKyOoom2DqyeMjOXQO2wTaHOmnQTs+BwQ3v64S5X1AjLnYJYtCA+Ox7wpCwox"
        b"uKxQT3j0s8/rc+jlfAHoXAaoooXDiZBHgccy5smNCj8+5UOzw6tqxG7MxLlDv3zTvcWnnDaY"
        b"gSd9qjl+/xl9uE/ZhV7KpMXZlYBZnNltn52hhV8WL0VYjBPTb7uFv2pqzV+4bv0CkziXO0yV"
        b"qewAAAAASUVORK5CYII="
    ),
    "NEUTRON": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACIklEQVR4nH2T30uTYRTHP+fZ"
        b"u72bm9veLGQFhSKhgV4UXhgV9Ad0GYQKXUV42VXdSUVQf0EUgXfddBF0W2Ah4SZFILiKAgV/"
        b"ZCbbq+aWe7fndKGjzabfy4fn+znn+5zzwCFSVXm1rG2qKgfdMa0Ox8fVAMytET8WY2IO4qhK"
        b"K5DToqzcFbEACy5hT3F/+Th4orQAyH4zInp9UtNtUU5GQ3iJKJHib0qVCItPz7GIiLYG7JmH"
        b"p9RLuQxUq5AtUtjYptafIdYdpqMcsPzsAvld5y5IGs0jWU0mlLPrAeVMhMhIN8OJGO7ndWYf"
        b"fOH1+RQZW2XlySXJN3ewl20sS39V8VyDvdHDo64OhipAqYz9uMbtiXneHo+QlHY+PR6Q4r8p"
        b"iOhVMGJIZ4sUrp1itKuDoZ8+O4UiAYo5k+JeXzvJHaEWKpGuF24aoxPCBhYNG9oroKoYEZxK"
        b"gBVwEw6RisXaGrbuaQIEFtuVILq4Ta5URl2XMIJ4KUypRu77Fn7cwdHwfoCqvBCp1XZY6olx"
        b"5P5X3nxY5Q6C74bZXvZ5/zDPLUKExFLJD/KjHr1pD8ZVzWqO3pCQWSqxcTpO+miS8Nw6vjGY"
        b"NnBIMFt/wP8Xaa+bmzn6DHSWofrNZ7M3hec4BFt/yD+/KEVQgcY9aKGxKfXSMToHT3BlZoWX"
        b"05ssvLss1Ubzgap/GlWNz/iaVdV4PeKhxiaAqkyqRqcLOjo5r9FGcKP+Ag4e9uZLAX+cAAAA"
        b"AElFTkSuQmCC"
    ),
    "BLACKHOLE": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACL0lEQVR4nKWTTUiUURSG33O/"
        b"mXGmb5xq/BkdGFu0SIcw/FlYUBQVROFGmEVhLVxIFNhCgnafs4ksNyIU4iJxqYFB4CaCKAzC"
        b"RUJ/UooUkYni/+/Md+/bYpxK0jI6cBeXe+8573vuc4D/DNnugIQACYWnccFxGJGk2XFWMmFt"
        b"VYx01D8oaM3F0lwtNHLh5bDYt15mlYmA2XseAgIHIkkYAPjcmwjEaqLnJwaGL3b1j1Sup42n"
        b"uqxgiu+vDkC73SKdQ5ttZjc9EZud8HL8WsPD26eW9wR9GgA3lqk9WqLdwYZnHGvcPe7An30s"
        b"vBOxARxc1+lYTjikJqM1Tfvq+mrWU9ryeoTcEOtqSnN9+XTb9bKuhZ4Hg6GSiMKK+1YBpg6W"
        b"xFZHZ4B4/HBH/8cDqbRWXkuYdimuphhDUUp4/9GH8PyEOhYKB6Lu3KwPAVWloMQP4bSswIIv"
        b"xz+7mFKAyI8uZX2QsrCcUmtGPLAYwOLqMgxXFOC+hkGRr8RW+Db55URF4SJJighEMt/ksTJW"
        b"Kkrz1yK2O6WX9IwnklcArTNssDlip9qLq9iWV8p3l++dPRJzf2kgAVAEfHL33BjH6k9PNyPO"
        b"9th+AgI62AQHR5rK9YuG5zcuHZov3Os3IdurT1ZHU487znziaNPNbUFyHKgWAJKE4ZsrQRQF"
        b"E7PDXy9QIxjO3/UKlcXdIskhMqHQ0ke0ZFT9TqDzE1fS8ZOtuVuC86cgIezdNA9bzsHOEv2l"
        b"6nfgTv8dbaJyDAAAAABJRU5ErkJggg=="
    ),
    "BLACKHOLE_SM": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACL0lEQVR4nKWTTUiUURSG33O/"
        b"mXGmb5xq/BkdGFu0SIcw/FlYUBQVROFGmEVhLVxIFNhCgnafs4ksNyIU4iJxqYFB4CaCKAzC"
        b"RUJ/UooUkYni/+/Md+/bYpxK0jI6cBeXe+8573vuc4D/DNnugIQACYWnccFxGJGk2XFWMmFt"
        b"VYx01D8oaM3F0lwtNHLh5bDYt15mlYmA2XseAgIHIkkYAPjcmwjEaqLnJwaGL3b1j1Sup42n"
        b"uqxgiu+vDkC73SKdQ5ttZjc9EZud8HL8WsPD26eW9wR9GgA3lqk9WqLdwYZnHGvcPe7An30s"
        b"vBOxARxc1+lYTjikJqM1Tfvq+mrWU9ryeoTcEOtqSnN9+XTb9bKuhZ4Hg6GSiMKK+1YBpg6W"
        b"xFZHZ4B4/HBH/8cDqbRWXkuYdimuphhDUUp4/9GH8PyEOhYKB6Lu3KwPAVWloMQP4bSswIIv"
        b"xz+7mFKAyI8uZX2QsrCcUmtGPLAYwOLqMgxXFOC+hkGRr8RW+Db55URF4SJJighEMt/ksTJW"
        b"Kkrz1yK2O6WX9IwnklcArTNssDlip9qLq9iWV8p3l++dPRJzf2kgAVAEfHL33BjH6k9PNyPO"
        b"9th+AgI62AQHR5rK9YuG5zcuHZov3Os3IdurT1ZHU487znziaNPNbUFyHKgWAJKE4ZsrQRQF"
        b"E7PDXy9QIxjO3/UKlcXdIskhMqHQ0ke0ZFT9TqDzE1fS8ZOtuVuC86cgIezdNA9bzsHOEv2l"
        b"6nfgTv8dbaJyDAAAAABJRU5ErkJggg=="
    ),
    "PLANET_METAL_RICH": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACsElEQVR4nG1TTWsTURQ9972Z"
        b"yaRpalvERcFYl9KF4EbdqAhWFBREJ7jRhUjAoihUo+JiOlRKW5WSKkgqqCCITMRFoWtR/Fro"
        b"QkR/QEVFlImJJjNp5r3rwiZE7dndy3mHe985F1gBvu/If3uu6xrMTCvx/wIDbdK9QqFnaupc"
        b"2nVHujuERCefOh+OuS55nqcLE5eGhWGe1kptbTabEqAmEW5Ug2jWm5kJXNcVnufptgADVHIc"
        b"Ue7rE7XM6oeWZe43pETUaEBrBoiQsCzEcRyE9frRC+PXFnzHkdlSSREAtIqpsfx8b0963696"
        b"WB1Yu26+EgQbwlp1o9JaMJMyDGlKKeK4Ee+saOv50NAHIt93ZDZbUlfGz2/rspNPGo1m5eCR"
        b"42cymcFFAPrB3eKJr58/OrFSmgGdtBNmvR4+zY9Nb/d9RwoAKBROJYjJM6TQA5l185nM4GIQ"
        b"BGsA9O45cPiR1hwRkSTACKOGsu3Etqtefnc2W1Iimy0pAAkQtoRRQ5SD70MAuL+/PwJQfv/2"
        b"zXoSMAHWy/+tLdNkZtoBAAIAoshmMJa0ZtSq1U3379wcqVQqiVfPHm959/rlMTBLZu50jUAI"
        b"AcAAgFSqi6OooYgIIOhvXz4dun1jei8zdwkixIqZiP71fwkARLGYM0+e9GoMnrUsi5mhYqUU"
        b"M3cxM5TWmqhtN0shxK9aWKZuew4ARC43FwPglEWFMIpCQ0qTwczLM7fWZIABROl0t9RaXR8d"
        b"9YJiMWcKIrDvOHLk4mSZtc6SECpp28aySMxAk8GxEES9q3qSlerPBUqpad9xZC43F7ej3Irn"
        b"pJfflbLts8wYtiwTYAYDqNXDQApc/7H04rLnPYn/5BN/X1crkQBQmLg0LA1zcxRFIIglqPDW"
        b"qDcTtKJPf1b6H47z/yl3TGl0WAkA+A0CJFxe4dE2vAAAAABJRU5ErkJggg=="
    ),
    "PLANET_HMC": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACkklEQVR4nG1TTUhUURg9331/"
        b"4/hDGkTLxDCjRdAm21gEGQS16oYFCbkYSxgsU4g2jwctpChLpWLCbQgvIgShFkETRVDbcOMi"
        b"0hYK+cZJ0zfvvXu/Fs7YKHOW957vO/e73zlADUgpjd1nruuaDFAt/m5sk1w32zQy0tc4MCAb"
        b"qhqJmmQA5LoueZ6n72R7u0nQIGs+ESexAVAM8ORqlIxPTfmB67rC8zxd3YCklKK5uVk0meuv"
        b"bMu6IAQQRQm4rGNbJhKlglIp7n2cm56VUhq+7yuqzOz7vrrV3zPT0JA+H4bxn9a29pmV38uH"
        b"i6uFo5pZEFgZhmERiUSzOp3ee/Dz3NwcUaX49sCVrpRt56NEFfuzd2+2tXcsANCTD70biz/m"
        b"pWJosNaOY1thWPr46Pn0SSmlIQAgm806xPCIWB9oOzTT1t6xEARL+wDsuXot+5pBITEbAJml"
        b"Uqxs2+4aun75rO/7Svi+r4DAYXBnFCViZXnpCABuadkfAih8+5JvBdhiQG99F2vLNJmYTwGA"
        b"AIBUymEAEQMoFoNjEw+8gSAInPfv3nR++vC2jxkG79waQdAmAJgAkE6neG19Q5Uv9eLP+Yuj"
        b"7uA5VjpNBDCDqSxWARMiABCZTMbyvKd/CTRu2xYDrJihWOk0A9AMXaXMQgixEYYFdtI5ABC5"
        b"XC4BwBboSRhGm4ZhWFprZpQt8F+ZwRzWp+sM1npibGwqyGQylgDAUkpj9NnLAkCXiEilHNvk"
        b"LSQAx8ycEBE1NtbXra9tzFK9eV9KaeRyuaTK91v2HOrvOeM4zjCDuy3T3Bbf3CwFJGji6/df"
        b"9/L5fFIei3ekq2IqABjO9nbbBh2PogjMFOkofjE25QdVGWLUQq0oV73SxK5I/wMdFka8ejpO"
        b"JwAAAABJRU5ErkJggg=="
    ),
    "PLANET_ROCKY": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACmUlEQVR4nG1TPWgUQRh938zO"
        b"7eZXE0QEiyQEA2Ih2KhNFMEIglaOWIlEOTBwiUiMoMWyoBgCcuQHxZMUNjYrFoFUFiFC1EbL"
        b"FDZiRBAxm+Q02d27nfks8uNF7pUzb77vfd+8B9SB1lr+f+b7vsMMqsf/Hzukcb/QeudOf8vA"
        b"gG6uKSTqkgGQ7/sUBIG9P3yzTwkxZGx2spoZSURVAFNJeXWiOB1Gvu+LIAhsbQHSWou2tjax"
        b"rwmvVM65KImQVqrgLVIup5AZE23E8dXHUy9mtdYyDEND2zOHYWhGBvtnWpqbLsRJWu7o6p6J"
        b"ln8dLq+tHrWWBREbKR0lBGVZNTuT23NwYXFxkWj78d2h/t4Gz5uvVs3ajYHbtzq7e5YA2GeT"
        b"oze/ff2ijWELWOu6rorj9O3YxPQprbUUAFAoFFwSMhBEtqPr0Exnd89SFP3YD2Dvlav518xI"
        b"CCwBctK0Ylw31zsydO1cGIZGhGFogMgF40RaqYpfyz+PAOD29gMJgJWPHxa6AChm2M11sVXK"
        b"YYI4DQACADzPZYArDEZ5NTr2dPzRwFoUuXNvZk+8X5jrZ2bJu3+NAIoBwAGAxkaP09XUEAQA"
        b"tt+Xvlwae3jvPLNpJBCYmWnz8h8YFQAQ+XxeBcGTdQYmcjnFABvDMMymkRmwzLamMwshRbwR"
        b"r3gSJQAQpVIpA8DUEI8nSRpL6Si2lpmxpXqnM4M5aW5qkMbayaA4HeXzeSUAsNZajo6+XLGw"
        b"lwWR8TzX4U1kAFeZOSMiam1tafj9Z33WqMqY1lqWSqVsx8rb9hwZvH7W89xhsO1TSu3IiDeS"
        b"CITJd58+P5ifn8+2xuJd6do2FQDcH873Kcc5niQpBFElBj8vFqejmgwx6qFelGtUOtgdQPwF"
        b"wN9K4hiAwc8AAAAASUVORK5CYII="
    ),
    "PLANET_ICY": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAC9klEQVR4nG2TTWhcZRSG3/N9"
        b"370zd34ykzETtfiDWQiiSKzBpkJDA7YuhIIodyMIblx0o0j3TcSVG6W6qV0JuvkmJSI04EJC"
        b"XIhKKm1sNmMpGAydaebnzs/N/f3ucWFb0rRn+Z5zXg685wEeUZpZEtED2jqzYmY6PKsOC8xM"
        b"RGQA4LcOT7T2Ohy32rxINL7bF0SUPWTAzLS0tERElK01x6eFFB/1uv7xLGFpTz2RrP7V/bqz"
        b"e/sCEfUOmtC95QYg+lchnnS8lXyxdMbOKfijfZgkBnOGvFNEatKeP+y/7849fUVrLV3XNQIA"
        b"Go2GcIlMTbYvlyerZ/xBf0hj7zthwqsQlEjLhskMwFwrVWo/rF7vndje3mbNLEkzS5fIrFy/"
        b"s1CtVjfGA29wfKby8XTR3gFgfrk1+sRP8VSOkl8HgfmgXJksjj1v4+3Z+kmtWSo0gLVmMxcG"
        b"WFY5K3usYP84XbR34hhTwka6MONcAtQOgFs/N3siNdlZO59bWLnWfvPdWfpJuC4ZoJYjonl/"
        b"uC9GUfoiACMEjAL2brTCud//GZxIErwQG5qLo/0sXyyDmE4CgACA2DCDOTZJjCjD0Y2b3jml"
        b"EN5o7Z+67cWzMzV7a7s9mmVpvZamsSEARAjuG1RMxswwzBksy+ZhmD4H4O+9cWSB0a+XnT+e"
        b"f7y8lUbRCAwFZgIoBgBxcZOtxZemfSK6kHeKLKRCyVHrAHaPPVtaDTK8tX5z+OV6s/uFsKyS"
        b"klY2GHT7BWV9AwB09/P4+y1vskDpv7adK0Rh4E/krW/DJD1KtjOvlI0kiRAHQVA/Unfu7HY+"
        b"feeV+vmLm2wJImKttXzv5Wo/48wlwJQrk8VUOWczoeajwE/8kRcmUcj1I3Wn0+5eKdHU51pr"
        b"+eGrSO/DcZ5ZLBNll/9snSpMTJzLjHkjXygKIgIYGHrdnlTyq83Wtc+WFxfTe5c/QJfWLP+P"
        b"FVhrjk9btn1sPPQghIyjoX/Jff2Z3gHg+FEkQ2v9EMoHkcYhpP8D3rSJSqTpSXoAAAAASUVO"
        b"RK5CYII="
    ),
    "PLANET_ROCKY_ICE": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAC+0lEQVR4nG1TTWgVZxQ995tv"
        b"3kzyXhLzng1FROmiixCpolJ14V+pAQ0KpWTMpgUXumgFSxtLdy9TuqhIadWivNpFxGph4m/E"
        b"YlvCI0pF7EIJ7gQpwaho8/4yf29mvrku5ImJnuXlnss5l3OAN8BxHA2gebNiuSyZmRbuvjZg"
        b"ZiIiBoDTf9zqfPToCfthxPZ+ywWAIrOwidLWvnyVODIyQkSUHhkd7xeaOFB5+mSDlkZah0Hx"
        b"DyfHfm40akdtosqrR6hFHhsbE9VqVXiycC5jtu2SUkcY+EiVAjPDMEyoVFUCt/HpN59/ctVx"
        b"HM2yLEUtz5ZlqUMnfh9fVCjsdBv1xpKe/HjdDXr9MHpPEOmgF26FoCQJow/qM/f+6evrI2qR"
        b"D/96blN7e/tk0/frHw9s/GLZ2z3TANTZ8Ykva3VvaS5r3nw2W9vTlstlfW9u8uDeoS2O42jk"
        b"OI72+HFOxln3Wkdn96aurHZm946to64bLTZNkUgpIwDTAB6Mnr92yPXjz1SqOIma24f3Df0p"
        b"LMtSyMMAY30QeKJa8/oAKF0XSkr57PrtqbVXJm5u9OO41/Oba+MkTg3DBLPYAgACAMJmxACi"
        b"VCl4frj6t0sTw4Yhw8l/7267/9/MqpW9707duHVnVZLifaWUohf/CF4eyHZ2MZgVmCGl5Nlq"
        b"/R0A9x/O/K8zc3XZkrdub1izYipVyRyYJQAiIAIAUSqV9P3WVo8JRzOGySQEurtyZQAzH/Vv"
        b"vuj64cCpC3/9dPr83z+CRE4ImbpzjSqJzl8AgFrJO378TLef0R/qMtMeR02vkO865XnB6oRp"
        b"vaZpUEmCKG4G+UJPW2X26bdf7xsqlkolfV4ODpecAd0wLuu61JRSSOIISqmYQAoEY1F+MdUq"
        b"s1fZCHYvN81wcHAwfdmFYrEobNtOvz9xdls22zGcsvowkzEFEcAAPNetaETHatNT39m2nbSU"
        b"zytTSwkAHBm90K/pxrrQd0EkIjCf/GqvVVlYuNcw6DhaK7YLUSyX5cIGPwfBgYZNxwPFcAAA"
        b"AABJRU5ErkJggg=="
    ),
    "PLANET_EARTHLIKE": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAADSElEQVR4nD1SW2hcZRic7zv3"
        b"3WR3c+tuDKkXyIvR1HSxiC+KQWOKPmlsQQrWCraC2CgVFeqj+NT6qMSqLbVIFG1FKwGVglrs"
        b"QytUS23UWlNNN7sbck4uu+fs+f//8yFpBuZxZmBmCBsQ2juNnlaKgHWFmUra8aEAwE1AYTLv"
        b"kZ/Ttgkk243a4fupCQjxTfnu0+gWgwzQxNbOUkgxdLVxrlANfyj8k5xvHx8q1gM3SMkJebWO"
        b"nokpCQASAoRePI3uKI5yeT+flIDkm+rBB5oys0+puGxSYxFR6nDH0c3B00eG+h+pzC5EOcfN"
        b"KwB12jstm1QcZ5XxVTYL/dPV8Q/Ea41qWyCxgaUJIIBchihEGXPHS7vLh0/+fG2+y3GLilsp"
        b"AsvEMtCF+Mc/nziGrBrlmJa2tQ0e7/V6zhuCEi1GN3QKY/IN/uvIxxcPjgz0FyMjoWWzrvCW"
        b"7lL4ycwbD0ugRmgF0eTjb+0v9w3OAjC7Th3Yd6F2edxOwUaLsh22w/i31zyNM8byDHOmpC81"
        b"ESwlM/uNZWT4lsEvy32Ds9dXKpsAFN4eefVzV3FsCBYBlo61hqvv/fTygccGO4NlzrhI/61+"
        b"26WRDCMRuh7N3QlA+ttKMYDFr698d7ticQgwACCAsMOSqBvbdt6KmNME5LqeBqBYEyqr9fKu"
        b"L155obJS8yYvTN137NKpZwGxSAAAtL46EaykxiAbAGzOGAE0EUAC88vClSfHjj+3XUFnwAAp"
        b"iBA2PrPukS4ugDiR0Ns+VJ7zuOMjdllEYKwUWkFnSADSMKCNZGEm1qs66mvfceKzOeTYpJ65"
        b"eA1tt+WemdRNk7BFtgGEBLIuupksAFpWu8Ou1XH05ZGxq4mEHtsmkMUw9O7qfWg+aw88DyKx"
        b"fMuGACJQgjWCQXbe8cwyf7+l771DU2fRYRlfGDdQZ7+g/1iYz7354KGTbXL3OIt3hjwmu922"
        b"7ewaYSjiRu6de4rv7+lEkMQ6cqjhNwgAJqYkWPXRk7bm7a39xWj5P+CrldcfbaE6LLECCane"
        b"9h0n9gyP/T39Owqxjh0Yf/nDp1AnQAggmTgrwWodPQ2pWJbxZahYWBrJIEFxrYDJX5FvLM36"
        b"gb9ZGwfNd0dRA0j+B35/liArMPEoAAAAAElFTkSuQmCC"
    ),
    "PLANET_WATER": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAADUUlEQVR4nEWSS2icVRzFz//e"
        b"+z0zmUzzrG0lxiiihGASjYkPXASJiOBCK1JcWFuxVcRGKLoUFFxItUUERWKbYKtmIaVUXWht"
        b"fOADNK40lmI0LYYkTTKZmczM/b7v3vt3kVTP/seB8zuE/8J0YBJtqUCU1rSIg9B6HkwcAyYF"
        b"LVV0EDJb5UXcEOHKm49SHWASV/G9U2hlDzEA3DkUrjcw7HIpKVyYXy3ML1YaH38oXGmJoyxx"
        b"ENU62saOcAQQE8D03DhaS0bn/ThMujqRnD138d6NWnLQGjPgbCJBIvOVmujefs34XbdtX/xt"
        b"Vue9htBAY4UOTHK70WjwVN3kmiP76dcz77MIR63wgKwKwQZEAFQE2KyUC8Tzh5/qPf35tG7x"
        b"VGhEKhBJT/OuGyL92fmfJuHnRqXbKN+xK/1gZ55/YZBhax2nlYzZNm2kPH7s+OxIf09YcomW"
        b"Kq1pMTIUrr81deE+5zWOyLRYGn/25kOD3flLANyeY38c/PnvdLdydeFsZkgGaq1Seim1mPbj"
        b"0InmQmi/n0NUqZYPWfK4vyt/ZrA7f+nyWtoOoPD6E52f+Ky1g5BEJF1WtZDR7R+fnX2w73pU"
        b"RK4R2dyfSy3Ouj5kVbq8om8BwNc2+xpA8cyPq10GnkfMbtM2mFTAOqkP7h+GFlkC8pSyDBjJ"
        b"GRbWzcBjR39/5p+1NHj3i4WhE9+sPQmwJDAA0JZ1IlCyCJACAEW+A7NlEiAYNzNvHhl95dcH"
        b"DIuYISE4Zab/P7N5O2SryyBRLCPYv6dxwff9E8ILmZmd4ro1TsTEDoIzh02RAJiJpGBdKnW2"
        b"7zg18QPywqVw579D7sad173n0mpC0lPOMRMcb5WJqzAcUhkXhPLVxGuHO+aKZQRCeeDisg6G"
        b"+5qX8rn4aSLBws8psAMzDDMMGAYkSebaAiTrX91z68Abb3+EbdKCBTRWRBDamVmdf/mFntPb"
        b"Im+3JJ4mLyYZNSkZ5ZWI8grMJZltHL27t2df7CPRNe2RRI0AYOwIR9VWtGVGq/6esIQycPLb"
        b"i/cnxvW5tAoGmc72Hade3Nvx18kvUdA1eAAqx/dhhQAmgHhsiqNqHW21REvphdx7E8ojw0g6"
        b"toZ49UM0Fes6LAShdRHq7zyMKwDxv1WCpK1WEzvgAAAAAElFTkSuQmCC"
    ),
    "PLANET_AMMONIA": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAADPUlEQVR4nEWSz2tcVRTHzzn3"
        b"3vfmvZm8TJKZZFrSioItFhRDqgZFXBRNEUEKxrXaRakbu/QPcC2u3EjEinZRoRYX0WykIGQn"
        b"VooSYm11TNL8mMlkJi95P+6957hIol84y+/3e+D7Qfhf+GjxUjOzRURekUHxjslBDICFx6yA"
        b"0FTEC5OYRrR9+sVvMgFAOnavLMw1cuYYAABHJ3fTXLwEZX1vN60fFHbozOQTHRVoS0aR7WTN"
        b"pZszEQIIAgCuLFxsFDkk9UpUqFq92N5YfgXZXfVepnPLihAtIV03QTzfnDi50e0OkmqArgfQ"
        b"wfuLl8Z17qp7TC6pit/aXPs8DnA20B7SHMD5wyejkMA66ZcOP3jy5NTt7WJtTDM6IltEGZcy"
        b"Fgb5+urql0lMs2mOgyI+/5UEEz8jsvMsvJc561mGQ8PzDzd/u1BtjvatoNKlVxQ36rvrfz14"
        b"NanRhV6K/ade+/Ra0ppuAwAvL757tdy5O5eViqxjFxqtD4rsQ+4FdwLlmUwsHrpp5Ly7ZjRL"
        b"MvHsd0lrul2m/4wDQP2xlz66lVuTE4pCRLWfeR+H9Fxn694berS6RyowdrfcHUOUqf1MMB+0"
        b"zwGABLVTOQD0un9+/7hR3gggH+4lEgYknv3zp4JzOWHhUYH2IuKsJ3DZ5vTvC++8X6Yb4fq9"
        b"+Zmdla/fExAlcsjKMTMCWIBOUQMAaNIsIJ4QwTGy6//61i+33nyd0MaKAEqLgij/MXMUZaGX"
        b"IYlIeHby7Dqh/qISkIgIZ6XyBC5mRrAOGfGwWQREKaJ+6vsVk9xo29WE2HpeHvxdq8W1z/Zz"
        b"XxhNWoSFBeSoi47NAFKOJIoA8frTz7z8QERCEibBTMJ6o7VJqK8QgdQirZkBRMTB0SkCbI4E"
        b"4U7f/zg+Nv7x/dW7I8KlUO8RdAyK73YHyfmZF247r+cY4E5cIRwZ0jqpGT1cM5oF+/2UPxkK"
        b"GpcRqgU7Z/xBfIAAAEs3Z6KJSqPpSHSrOdpfWwPg8o+LqHhqP2MABFdRyY0Tp6cfFtsr9X3v"
        b"DLLfO/P2Dx0UAEQAaS/NRbaTNa2gCrmUkWhykGG9aE0AALSgvfXTcF76ioHQR0ayE7PfbgOA"
        b"/AtwksV1GyFD6AAAAABJRU5ErkJggg=="
    ),
    "PLANET_WATER_GIANT": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAADcElEQVR4nEWTS2yUVRxHf//7"
        b"mG/uzHS+4THQBlshJthCCtYqlgW6IIaGqBFj40JXEkNQoyCJjxVxoawkbkyMirZEiUGCxEci"
        b"MTYlmIoLY4yKCaKtpdVKWzsznZnvde/9u0JPcpZneQj/Q/uO/lVNbGQypCJQ2pUKygKAy4j+"
        b"aUZBILUTitmU9cJHR3oigEncqEdeubLWIy4AwODOzprR1s1e58rs7Erl+nyt44EHNy+WyzLL"
        b"IETUyKpDhycNQEwAaPilK2uRJWVTrCSV1TKZ/HrunnZkDzrnBtklEhCZzsmxDTflT/QP9M7/"
        b"NjVdNkHRAsuLtO/o1XXWqqJAZk055y5O/PGuR36PZQ3ybUjKABBIGjCn9VLgnt3/1N3nvvzq"
        b"yhoTKCsSJUxqI+5ZV4wvjl896UVpj6JmY9dW9353Fd8xhAU7z3Ylg/dhM1YnRt+5tLu3r7Oe"
        b"2EyqLE7F4K6u2tmxy/d60bFbcb1++tjAoaFtlRkA/v7nvj/47U/xiKZYMKeWZEk1aq0Xc4Yn"
        b"NHJeBEq76Z/rpt2MD1nWvGNL+MnQtsrMtfloHYDKm8/3ns2rKPYQEiDJWdsx5e/87PTl+27d"
        b"vnpFhKHMpmdqa5wXA4Jjmp6PtwDg7k4TA1g+M76wKeO8JoIHSUCASRlOI7vj0ZEwFi4rkrLO"
        b"+bRpkdVwbbY2uPfAhSfn5pvB8bFfht748NfHbdySnLbg0xb5tA2fNMll7WQJIAUAUivvksgR"
        b"CYCdv/SjffiOR87vtU4UvCdIStmCBAEAM0hLQCdZ/TpILDVawUOP9f+ZC3KjpAoMEl5L66wT"
        b"BSKGkt5DaCIhASEYMifYR/UNG9efOju6WBYa3n9zYaa0qa/nbRHkElWqKmk6WBdCVqYCaSpC"
        b"mRDKhCzzlVRXNop8uGrsyKtDvy81WoEQinmpEQV3bb/l746iOQASTLpDgRgg2P8UiqSpBrD1"
        b"8f7bbj7+wVtXVwnFLIDlxUBp98PUdPnpF3aeKxdoRAATJA2RDhXpsiIdKoDrkuuv929fv78a"
        b"UmJbXhfg2gQAQ4cnzdry+mqUWNXb11kHVnD+8/nhNMUAbAsAbFd36dQTz9w+9emZuYpttbQj"
        b"Wvni2OZFApgA4pHXZkzUyKqJzaRQzFu2djWGd4XJjVvfOzkTLizH+bCoHVsTffxy1wIA/hfg"
        b"FakdfrPq1QAAAABJRU5ErkJggg=="
    ),
    "GASSY_1": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAC2klEQVR4nG1TTWhUVxT+zrl3"
        b"fl9mEmdUJCJiVwWloqH4U/zJoikUsQvrW3bRXbvRRfcm4sqlddN260LeWKnFKCIiFgRLJ7Qq"
        b"aa1gqqnYRjt/LzPJvHvfvacLjZroWZ7vfN85cL4PeEtJFCkiWt6T61pEaOWsfoMsQkTkAED+"
        b"u1++9+x3cf8aIRrtvsCZiPwbAiJC4+PjRER+5u61Ma3pyF9zj3ZJXyk9GNg/f5083ZjrnSKi"
        b"5usitEQGajw11eKS2nBuICgezOczmJ9fgLEpiIBisQBjbbPdij/b9sGhySiKVBiGjgGgVqsx"
        b"UegKMvx9tTJ0sDPfjeMezhiPKWZKU+d9HHetd1KpVoZ+eHD78p7p6WkREUUikSIK3dTNs3tX"
        b"V6o3OnG38867e44G5eosAP/w3s0vrO0c7i8aL158eXAg0+50ftq26/C+KIoU12rA/UuXck4w"
        b"Iey8LpR+DMrVWWO6awEMDW/cer4dx33rjDIu0c8aDZfNZvb+fOPsR2EYOg7D0KGCnFJq50Iv"
        b"YWf7mwFINjvQB9BqNv7eVMjnM0zsldLQrH0QFEUp3g8ADAAuNcJCxqUe3ibb/7h99UtjFnNP"
        b"Zqd3tp7OfM5gBSEQiJgYABGDF1++0VkjCaxzXsGmzhdJPv3t1oWPmamomNA3VpiIn38MyCdZ"
        b"JDYxAMD1+jeZLaNhjxingiAQArkkMU4xFb33sKn3WiliZhCR5HJZjuNeq5SrfgsA9MJ58ujO"
        b"xVULKR5nlC4mJkmJWC35BAAEIgD1h9etKTz5Z+745vc/OVav1zNMRBJFkdr43oGWeIRKKzdY"
        b"LmsAAiAlIgsg1UrT+nVrC3NPG5OVTP5kFEVqZGQkfbVBjjHRhL/zy4UPV5VKX3nvxwqFPEQE"
        b"ANBqx02l+OvH52+dGJ2YSJcuX5auJXsCwMzdK2P5XHZHO+6ClTLpYve7LbvD5muBk5VBfCmy"
        b"MsqvrryuRbAM/B9ew3loYxcikgAAAABJRU5ErkJggg=="
    ),
    "GASSY_2": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAC3ElEQVR4nG1TTWhcVRT+zrlv"
        b"5mXeNC/NEGOhK93qSgWrJWmzMIKLbrRXUHDhomARFKu4nIwUBHGT1hZicaWFcsdaURpcOcZu"
        b"IiR0IQF1IzSC1cR5k9c3mTfvvnuPi3ZKm/ZbHs4f3w/wEBhjFIjuqzU7nUBEaG/vAwURISIS"
        b"APhydTse3vxNNgsrLT2XAUBThFtEftQf3Du4sLBAROTPLV+fDzh4J+tuPjf0SjWqgV288stn"
        b"3e3kTIuoKyJMd5bQaLjdBifJOg8PyNdjteiYqobI+xm8swAIYa2G0tpuv7fzxgevHblqjFFa"
        b"a8cA0G63WWtygyl7eXxi/7G8n6YTlH81xn6dwKV45wdZasW7Rjw5+e3579dmNjY2xBhRZIwo"
        b"rcl9fGllNo4bK8PddEfPPPnuwen4BgB/6aeNt26mw+OuyL0X76P6eKWfpT9/+OrsEWOMYqCN"
        b"xeXl0DtpWZCfGo++Ozgd3+hmxTSA/fPPPP7N7q1beWGdstYFvaTnOAhnT1/88UWttWOttQMa"
        b"oWI+VOa7nA2GTwCQxr5qDiD5Y3PrsWo4VlFMXimGCshHtbow8VEAYADIi1KEUPjSIs3tU1/8"
        b"sH5yJxuEK7/+eWj193/eFIISEcgd0j08iWBwV8b6hJV/E+dYBXC+9IWnVxavrL4koAjMcLYQ"
        b"ImK5LTioUqAobAEAvLS0Vnl7bq5PTGdq9UgUwfmycCCKAA/ypVdKETNDEUklCDnvp0lcr38O"
        b"ADRy3vmL1yaLqPJXEASRHRYlMal7nSoCIUI+OfVo7b+tvz967+XDzaWltQoTkRhj1MnXZxL2"
        b"0KyUi+I4ACAASiKyBJQqUNR45ECtl2xdndpX/8QYo06ceLq8e6HZFG61yH96+doL4/WJ973I"
        b"fDhWg/jb1PXTXpcUn91ey063WnPl6PP7wjSyJwCcW74+X62Ez/azHRBzUQ7dhVP6+e7ewD2A"
        b"4w+J8gidTifYm+D/AcnTd7JimQDPAAAAAElFTkSuQmCC"
    ),
    "GASSY_3": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAC40lEQVR4nG1TS4gcVRQ9971X"
        b"VT3V8+mZgBEGF5KN6EbiwrgwmkUmKpqVVTtdiAxkzGcgybpSkpUIkmSYOHEEF66q/YRg4kJN"
        b"GxkQxKCbIIoohBA0GbvTna7uqlfvvevCzDiZzFnee+6He88BtkCWRZI2xVqtRDHz5vCDYMY6"
        b"6bdLyfjK8vGx1sLc6Ho+ScRGPm0sPHEioTRN3crysRklccRa90ypjSSiCsDC7UH/dHz0wzZz"
        b"IohSt96AGYRmJK52JkXO4Sdh4O33FCEvNIz9jxUGPoyx7TuDwesvHj57McsiGcdNKwCg2YwE"
        b"xU3bqfxPG6O1/b3C9Mzo9McIxq8SsbHWul5eVMa5qcl6eP7bxflnr117nDmLJHEWSYqb9pv3"
        b"j+weq/lX8mHVffKVg/ON6R3XAbifzp86MFz9Myords7BjYW+18uL7/YeWnguyyIpmgAunToU"
        b"DAdlaqrSBdseudCY3nG9320/ZIDGY3te+6yT62JYlnKotbrduWtJYPfn7765L46bVsRx0wLt"
        b"gAm7+kUl8ju3ngDAoxNThQI6N379/lEl4IHgiBgMuMD3WJB8HgAEAOgi4EpXelgY9DurOy9/"
        b"dHKu320Hv6xc2PX7D1+9obWRZWmhtaXKGOiyokqbIQAoAJio1/jvdm6lFLDsXO+vP179cvH4"
        b"S8QuJACVZSbCvf8ztKdQGa0BQCwtzXp7Di7mRDhdHwlYEFnjyApwyCA4kFNSkBACJAT7Son+"
        b"QHcmQ/8cABAziAj8xeKByZC9G0qJsKyMEURyk9AY4GL71PjIzdXe2/sOLyQ/Ls16ggicZZF8"
        b"ee5sBxCxEsKO10cUAAZg7qnQKCno4W0TI/90+xe3N4J3siyST82eM/9PSBJBaeq+PvPW3rF6"
        b"7ZhjzAS+BzADALr9YVtIOnP55s8n0/SKWdv8PnetyRMAVpbnZ2qe/3T3bgGpSBe5+OCFo++1"
        b"16RPBN7SjVtZeQ2tVqI23gUA/gXfy27+1IAknAAAAABJRU5ErkJggg=="
    ),
    "GASSY_4": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACz0lEQVR4nG2TTWicVRSG33Pu"
        b"nW8yk8ZmhqJFcKF0UYyB4kCsizZ2kVhEuhC/j2IhFMGCBdGFblw4jujGZRVKW3AlEubWH8Qa"
        b"XcW4MYvGomJaKriojRYbJk0y05n57r3nuGgHNem7fOH8LJ4HuEeaaWpoSzdfn7QKbK23FwoQ"
        b"AQoAq69M3HelY9Vv3tJDbrkNAFoHUwOybYEC9HYd1GhALs5MTBPh1ajyZM+LYYIn1Q9XQv9U"
        b"5pZb/11Cg2GXprxW+Z0fa+v54QIfSSBoB0UAAwSULcNHad3yYWZq9qcLzRQmc4gMAC4FZ87F"
        b"vW39tFqyRzaENvye2sdaeWCJIUEEspGLj0rValL4YvHYxIFfH4VqmhrSNDXkXPw2Gz9YTexC"
        b"W3h935tnXhsdq10DIJfeOv5y9+qPaZ+MiIiMJLaw0QvfT53/ebKZpoYdgK8P7ylGQUN8LkOP"
        b"jH85Ola71r3xx/0ARveefO+zdaGez3OTh2hbnX60jINzz409nTkXOXMuVoGiJezvKbFfXRkD"
        b"oKXdD/UArN38Ye7hMmnBGCMFwzBMsiMxyoafAgAGgBuJUR817wmh8/efj8+/cfRk++ZK8fLs"
        b"6f2/ff7Riz6KyQXwohRU4UXJe+0CgAWAvGi0ezuPlghBVUqXl56fe2n6GY6hTKrog5TvHruD"
        b"iGAzjzkA8JkTtULmljsWdGokMWqZYmAbjcSyEkPYSMJMlhmGWYfY8G0va5VhexYAaEDeVy+M"
        b"V3aquW7ZlPsigUAGUBqQpoAq0NtdTkp/dfJ3Ds1eql88USswAdpMYZ795Jc1YZNZRtyZWEuA"
        b"EhCI4IkQLDM9OFwsrXbDhYrd9X4zhamdXQr/onwXz++O7psaKdrXVTE9ZPmOFAqs90PLEH3w"
        b"zfUd7zYWFsLg8//J1ExTkzkXAWBxpjY9RPzEei6wJPmmL5477BZbW4XblnupPMh8fdJuNfgf"
        b"jsRcG0sVIjoAAAAASUVORK5CYII="
    ),
    "GASSY_5": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAClklEQVR4nG2Tz2tdVRDHPzPn"
        b"vveaaIspKAomVAlWbUXI0zYGaUUwlpZWlF4CLrpQcCFIBbuV8KR/gEbBYheCIChHUgx0Ia4i"
        b"qO1CFy7qTiE/NDaQWMU2995zZlyUF9ryvsuZL2dmOJ8vDFBZEu6sHT5MAcgg/53aNr11ZHzX"
        b"iam9O8vH7727X5sFHWgGZBakBzYztWc6CKfNeCabBaAB/wjxuXhpZWMWtAd26wNSlujIb139"
        b"u7X+VaGcwDLJBFQRhBAEM9+oaj914aeli2VJiJEs/ZtjJJ88MLYw1Nbjtes/e594auGv1aXH"
        b"Nq+uPumIAllVWgrJRJ9/9Iffv79SlqJlWYYYya88/eChQv14lbj27gefn+59/OWn5xZ+PDO+"
        b"f2LeUiNmrk2TGncr6qo+2z9BAY6M07FMr6kqe2R/d2Ffd3JpbXn5PuCet3tz8yatrZSaYNmL"
        b"61XKCodemnjgxRhj1hhjZvfujohPugRd+2NpH+D3j45uAZvffXPhIfHU0hBMVAiq1irUEXlu"
        b"e4P2NXFzr02U9T9XJt45dezN9bXVzhfn35+c/+zca9ksmIG5i5ljIO7cACgAOkH935SyIri7"
        b"/frz5ZOvHz14NKdm2N1Ag+PNzf93AKPOuQbQbpdWvLL+n7jMtQt1EclatHLOzbCooqEwFURV"
        b"UBXXIJrMN3emzid9DgTwV58dG6kbX1GRYTNPiITbQHPc8a27OsXQjTq9Fy8vz77R7bZucgAh"
        b"Qi4PjB0Lga9VJdTJDcdEcBwRpRhqB65X6WJn18hM9e0vWxFse0Ifz5e7oy/saOsZhOmg2wtS"
        b"Nbah+IdrOx4+u7i4mPqN29LVJxJgZmrPdCEcrJMB1Iidj5dWNm7JkA9K4sAo9zUo0v8DR1sx"
        b"d0prPXoAAAAASUVORK5CYII="
    ),
    "GASSY_WATER_LIFE": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAC0UlEQVR4nG2TO2xURxSG/3Nm"
        b"7u712jHgV5IiBVIaZCEvWDySwliR4iAip8peBUWiiIQLY4mG3ixyRcdDWDYooUmRXUMkS3ZE"
        b"hVIguYCEKJE7UtjgYBTtetd372PvnTkU9gK2OeWZ88/8R/N/wHuqUCop0M7eqYcPNURo9+ye"
        b"BkQIRAIAx5cWO/XLNdloRrLsTfjb5wwi2xrXO4SXLxOI7PHFuyNgddFWXn0WWavcTDY58uvt"
        b"m/H/9evLRJV3L6GWuFAu87/VKsvHeo5d9xub0ZBGCDYGAIHbXNgkraT+5rm/vAsLhVJJlT3P"
        b"UGvnsueZfHl6PtPTPSob9Xq+q29+NfAPrSfRABnDImI44zhQKpUo+uKPpy8eFfr7iVviY3N3"
        b"hpwD+0ZRq9emP//64uzQ6E+/nT57aWB/732bdYiJ2DaThBVrK5hCsWgBgAHg08VrWcO2aLS2"
        b"+e4P5wf7PlpZ9f2+FNg/dWT4vhMnkRApAum0ERjtukNH52a/Knue4bLnmS50ZYn5pAQRrwab"
        b"/QDkk46OSAPVB/89O2gdxyEiS4rAxFblXCGF4TcOamtrEgdRM91sYKVSOfrdwi/jL/xadvrp"
        b"0sk7/zz+IQ5D1WyEaDYiioMQsR9Q7Ifhm29Une0S10LDSkGMsU+S9W9Hyj+eSYGcJQInqYCI"
        b"AUAgMKxhorgJADw4M+MsexMNZr6u2nNCioxOjTFEOQagRSxrRawYzCTKcdgGYVVDzW7lYDt5"
        b"h3++dUDlMs+V5pyNk5SYlLybVIGAJMr0dLc11ytX/iyMTQ7OzDgMIkGppP7+fryqrPGglNGd"
        b"7RqAAEhBlABIWTNle3va0mp1oafTvYpSST0ZG0vfvjA5ySgWbf7e9Je6/YNLEDvCbhawWz7S"
        b"ul8hRTc6Hq9M/V4spi3nO2BqhQoABhfvjrDjnLB+AMvUzMZye8k7X9kN3J7aQnkvpMA20rsI"
        b"fg3ZN1zQeKyX6QAAAABJRU5ErkJggg=="
    ),
    "GASSY_AMMONIA_LIFE": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAC3UlEQVR4nG1TTWxUZRQ9937f"
        b"m58HU8bR2G5cGNkRQ2NjgEYpLiiNP6yct5OFiQSRBBbuYQgrdqJiaI1hYVy8p4YYICQuahMw"
        b"lXQSFkBkYRflJ2DaDm9m3vy8933fdVEHa8tZnnvPvTe55wDPQRhWFW3gZmcntAg20psJERAR"
        b"BACWr04N/fmoKVnvqbxz7G773zoTwQ369XrhqVMgIriFi+OTpOj44t/xHuec8vKl7MbMrq8e"
        b"Nukc0fzq+iE0ECOqcr2xyKn2fvQLfDCnHdpdB2MZRECxoJAZWX3a6h/a/1n9ShhWVRBElgEg"
        b"iqpMQWRbTv1ULumDzS41s+Lo98gN14mcMVZc3DaZta5SKeUuXZ8ef/vOnUgkrCotYVVRENm5"
        b"b/fsLfv0wUrTxa+/9/WJ8sjoEgB3+/LhT3srt6q9jDnNJMt7ynPIztRqmNgRQnEE4OoX2/Pk"
        b"pJbT1g0N7/ylPDK6lLbvvwyY8mv7Tv/czbweExQButXJrJ9Xe+fOv3kgCCLLQRDZSqWSV4zd"
        b"SQ/cbz3cAUByW1/pAbqx8te1Vwue9UDkSBGI2flFLaRpHwAwADx+FEvS6adxK0O8fP+NGz98"
        b"dLQbP87f+31m9+LN7z5OklQlSYpOklI36aPd7lMnSbvP3phuUSKtvtWKYaw4k9U//HV66l2G"
        b"8QmC1JAQrS2DCDQ7dDo2BQBeuDDmBcfuJsx0bouvRTFZY7VVZH0Bw0E5TzMpxWBmyecUt3uu"
        b"4RfcNADQwHmXz7/1wjYve6AV+WlqDTErQGid0QSQ3vCLheKT5fT0xJE/Ti5cGPOYCBKGUO8f"
        b"vd5wJIFWZEtbcxqAADBElBFgtGIaealYXG6kV7b5Q2fDEGrscN38t+EkmGpwv30ztr9Uyn0u"
        b"jiYLeYbIWj1uZ6uK8OW1pcKZWm3ODC7/X5gG9gSA+YvjkwWPdsUdA01IW0IzU5/Mr24M3CaE"
        b"YVXRpoyuYXZ2Qm9M8D/gyGSRKeRjJgAAAABJRU5ErkJggg=="
    ),
    "GASSY_HELIUM_RICH": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAC40lEQVR4nG1TT2wUdRT+3vv9"
        b"dnZ3djstS0A4iNGbFhKkRhECuAcbaggnnaMHb3DRg3cK8eQRvagHPehlqokHm9hEs6HERMI2"
        b"JMTGlgSMUqtU3T+zs52Z38z8nod2CS284/fe+95Lvu8DnlBBIIqIdmCtlmgRod2zejcgIkRE"
        b"BQDc+Ve8jZUVWc8KaTYp2u4zEdnHCESEZmdniYjstVv3pknrd/+8/9urRoka1zpbuLH6cb/7"
        b"31Ui6jxKQqPlOYC7S0v8nIx97br18065gmE0QJ4ZgAiuW4MxphP1u2+fO/PifBAEyvf9ggFg"
        b"bm6OfaLiUFr5Znxi7/lh2A9tEn4Ja5ZAnBd5bsNeL7NF3vAmGt/+8PPqqeXlZRERRSKiiKhY"
        b"uLF82htrXAvDXv/l559+b8Kr/QHA3ly5fyE29q0kjq1YsXXPKw3CcHHmxAtngiBQFASBqh89"
        b"qlUn/37vvgOnJR589dLkoS8iY/ZXHCfJYlNevH33c8Wqaq0ViNiK66rNaHB25uSRBfZ9v2gA"
        b"ZSI+HkUhxyabBCB1x0k00H3QDZ91ypUSIJaIQMTWdV1h0q8BAAPA3xuFxElqosEQ/WF8rHVz"
        b"9WIUm/Kvd9eP31nrvJMmRsVxiiQxlKQGm5spxSaNH8poskLEmEIrizzPrLX85sJPv7xBRC6x"
        b"gkkTYWbeFhxObGCS1AAAf9Jul/zm4SEzrtbqdWHmIjNJQcSutRa2yKzWmpgZRCSOU+Yo6nU9"
        b"r/YpANC28+S767/vKZU217QuualJcyZSI59seQVChGTfUwerG3+tX5k5OXmp3W6XmIgkCAJ1"
        b"7tQzXYb4SqnC88b11g5yIspAyLVWtP/AwWrnnwfzXGt8GASBmpqayh9euCTCl4ns/PXbr4+N"
        b"73lfxE5XqlWICABg0Ot2mNVHi9HaB5ebzXz0+Y50jewJAD/eujddKVdeifo9ELOxRf7Z2ROH"
        b"O48ETp4Q5C2S3VEeVaslGth59H8vVot5ZB7xDgAAAABJRU5ErkJggg=="
    ),
    "GASSY_HELIUM": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAC10lEQVR4nG2TsW8cRRTGv/dm"
        b"z7u3a9/FGymERMikikQsJGJFBBABFxiJIhVsSUEHDRTpcRBVykAFbaq9JEJI+QOgQ9wJFMsS"
        b"PoQj20nIOc7t3d75dnd2Zx6FbeTYeeV7M998mvf9gBdULKKI6LmeiDgiQkfPOkcbIkJEZABg"
        b"R6Tx9K8deWJ6QkTj/TkTkT0mICK0vLxMRGRX1ntLjqO+7D3YfiuXXDWdRvnH2tb3vWdbN4mo"
        b"f1iEDi4D4E6nw87My7f9af+q59UxGqUotQYRwQ8ClFr3kyT59J03zt+L41hFUWQYAFqtFhOR"
        b"MV54Z/ZkeHU0HKa7aXLLat1h5qqqKjscDMqqqsIwDH9qr228u7q6KiKiSPY+zHRWN680w+Yv"
        b"w8FgeP6VU18FgbcJwP69tf15ZfmTLJtYEbGNRqM2TNNfL7326ntxHCtutVrodruukL0+5Xp2"
        b"2nd/DgJvU2t9CsCJuZdO3p1MxjkzKyI4aZqawA+utFfWP4yiyHAURQYIXWK+PE5T1mV1AYBM"
        b"TU3lAJJ+OjnnevUaRCwRgZltEPgCh98HAAaAbfNU8qLQo/EYu1lx8c+1zS8ybdwHj3cuP3qW"
        b"fFYUWmV5gbwoKSs0JllBeaGz/9dYGiO2MMZxLKqytNYPPv5tpfsRk/JZMYo8F2bmvY0BkzxH"
        b"UWgNANxut2uL8/O7THRzZnpGiNjoIjeKlW+tgSlL6zgOMTOISFy3xqN0mNSDxg8AQPvJk/sb"
        b"G7PVBA9VrebroqiISB3kZD8rQkB++szZ+r+PH31z6cK5r9vtdo2JSOI4Vq/PzSVWJHKUMo1m"
        b"0wEgACoiKgFUjuPQ6TNn69u9J/dqoXcjjmO1sLBQHX6Bicj+fv+fD2ZmT1yz1i7V6z5EBAAw"
        b"SJK+Uvzd3Yfdb68vLlYHzp+jK45FRdEeSCvrvSXXc99MBwMoVjqrhj++PT/fPwScHAVxXyQ+"
        b"hvIhl8eQ/g/AbY3I6I/VMwAAAABJRU5ErkJggg=="
    ),
    "BELT": (
        b"iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAABQ0lEQVR4nO2Sv0tCcRTFP/fr"
        b"Q0UhJGgJmptqqmgJmmqs6Q0NgRG5tQnS8iUqKPwLFFpcgkdBuEVDzRIEbg3NjmFYmfq+t8XE"
        b"TMGxobOcy7k/Dtx74R89KMi4tXfWetZa8ysRBEFEdfxBAN53UCrlk77vvwFYaz2A1W7uHpie"
        b"rkkmU2wHgY3qa2wnDHncyhxUJAhs1NVjxwZZUqEkE3Ll+7n6KMfg/GxPnTtCqabi3qbclPLJ"
        b"+mfnFmUKoaVQE/TaOWka4yIOEMVJxAihm1MxywJG4SUV8za8tefGx+VMYt9puCtiFlA3iZAV"
        b"QxtM3AAq2sQRVWMaKA1VbaioXd/Ovv9Y2EXxZMWInBqRilNmBaoACvMIT8BiJ+zkWtHOQzp9"
        b"2Ow1dk8iAOWCTQAUutwfl/u0oWccIgoD/9FvNgoywKO0P4Iv4K19+iXCZPUAAAAASUVORK5C"
        b"YII="
    ),
}
# fmt: on


# #[PUBLIC METHODS]#####################################################################


def get_body_icon_key(features: dict) -> Optional[str]:
    """Return icon key for a body based on its features dict.

    ### Arguments:
    * features: dict - Body features dict (from star_system body data).

    ### Returns:
    Optional[str] - Icon key string, or None if no icon available.
    """
    star_type: Optional[str] = features.get("star_type")
    if star_type is not None:
        return _STAR_TYPE_MAP.get(star_type, "STAR_G")
    planet_class: Optional[str] = features.get("planet_class")
    if planet_class is not None:
        return _PLANET_CLASS_MAP.get(planet_class, "PLANET_ROCKY")
    body_type: Optional[str] = features.get("body_type")
    if body_type == "Ring":
        return "BELT"
    return None


def get_icon_data(icon_key: str) -> Optional[bytes]:
    """Return raw PNG bytes for the given icon key.

    ### Arguments:
    * icon_key: str - Icon key as returned by get_body_icon_key().

    ### Returns:
    Optional[bytes] - Raw PNG bytes, or None if key not found.
    """
    raw = _ICON_DATA.get(icon_key)
    if raw is None:
        return None
    import base64 as _b64
    # _ICON_DATA stores base64-encoded data (bytes literal)
    return _b64.b64decode(raw)


# #[EOF]#################################################################################