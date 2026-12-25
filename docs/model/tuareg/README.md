# The Tuareg model of the website

The files in this folder are adapted from the **Tamajaq–French dictionary** of the Soutéba project (*Dictionnaire tamajaq-français. Enseignement du cycle de base 1*, Niger, 2007), converted to XML by the DiLAF project (C. Enguehard, M. Mangeot and others), read from the [Tamajaq OntoLex](https://github.com/JehadOumer/Tamajaq-Ontolex-Project) copy, version 1.3.

**Licence of this folder: [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/)**, the licence of the dictionary. You may share and change these files if you name the source, use the same licence, and do not use them commercially. It covers this folder only, not the rest of the repository.

Text that the licence notice asks to repeat:

> Ressource issue du dictionnaire dilaf_tmh_fra_v1.3.xml hébergée par le site web DiLAF www.dilaf.org. Il est interdit de partager ce fichier, les copies de ce fichier, les extraits de ce fichier et les versions modifiées de ce fichier sans faire mention de la même licence ; il est interdit d'utiliser commercialement les informations issues de ce fichier, des copies de ce fichier et des versions modifiées de ce fichier. Il est autorisé de copier ce fichier, de modifier ce fichier, de partager ce fichier, les copies de ce fichier, les extraits de ce fichier et les versions modifiées de ce fichier à condition de le faire avec la même licence.

**Changes made:** spelling simplified, most Arabic borrowings removed, words and word pairs counted in the examples and definitions, meanings shortened, and some English meanings added by hand. No sentence is included.

**Limits**

- It is one form of Tuareg, Tamajaq of Niger. For Mali, see [`../tuareg_west/`](../tuareg_west/). Tamahaq of the Ahaggar is hardly covered in either.
- It is small: about 10,000 word forms, against about 97,000 for Southern and Central Tamazight. About a third have no meaning and show `?`.
- It is smaller than the Tuareg model of the paper, which also used a corpus limited to academic use.

`code/website/tuareg_model.py` writes the files.
