# Cartes ressources R-xx, partagées par toute la campagne (même id, même code, même texte imprimé dans chaque niveau).
# Utilisé par tools/acte1/etape1/vie.py et tools/acte1/etape2/vie.py.
import copy

def _toast(t, ms): return {'type': 'toast', 'text': t, 'ms': ms}
def _heal(n, who='active'): return {'type': 'heal', 'n': n, 'who': who}
def _boost(n, who='active'): return {'type': 'boost', 'n': n, 'who': who}

_RES = {
 'fagot': {'name': 'Fagot de bois sec', 'icon': 'glow', 'code': 'R-01', 'type': 'conso', 'art': 'fagot',
           'desc': 'Pour un feu.', 'effect': "Utiliser : un feu. Héros de la case : +2 PV, guéris du poison.",
           'useEffects': [_heal(2, 'here'), {'type': 'status', 'status': 'cure', 'who': 'here'}, _toast("Le feu prend, petit et têtu. Vous tendez les mains : <b>+2 PV</b>.", 3500)]},
 'poisson': {'name': 'Poisson séché', 'icon': 'herb', 'code': 'R-02', 'type': 'conso', 'art': 'poisson',
           'desc': 'Ça se garde.', 'effect': "Utiliser : +2 PV au héros actif.", 'useCond': {'type': 'wounded'}, 'useNeed': "le héros actif n'a pas faim.",
           'useEffects': [_heal(2), _toast("Ça sent la saumure et la fumée. Ça tient au corps : <b>+2 PV</b>.", 3000)]},
 'corde': {'name': 'Corde de passeur', 'icon': 'shield', 'code': 'R-03', 'type': 'equip', 'art': 'corde',
           'desc': 'Encordés, on tombe moins fort.', 'effect': "Tant que le groupe la possède : une chute (glace ou courant) ne coûte plus de PV."},
 'eaudevie': {'name': 'Flasque d\'eau-de-vie', 'icon': 'flask', 'code': 'R-04', 'type': 'conso', 'art': 'flasque',
           'desc': 'Pour le courage.', 'effect': "Utiliser : +1 boost à chaque héros de la case.",
           'useEffects': [_boost(1, 'here'), _toast("Une gorgée chacun. Ça brûle jusqu'aux genoux : <b>+1 boost</b>.", 3000)]},
}
def ressources(): return copy.deepcopy(_RES)
