"""Hero pieces on the slow engine (about 5.5 min each): Hollow Dark and carved bosses, to interleave through the night."""
import sys,json; sys.path.insert(0,'tools')
from q import add
from favs import KN
J={x['id']:x for x in json.load(open('jobs/t2i_full.json'))}; TA=J['01-hollow-dark-1-new']['prompt']; print(TA[:900])
