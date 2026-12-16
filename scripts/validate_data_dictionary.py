"""Valider le dictionnaire contre les CSV, sans modifier ni convertir les données."""
from __future__ import annotations

import json
from pathlib import Path, PureWindowsPath
import re
import sys
from typing import Any

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
NAMES = 'instant,dteday,season,yr,mnth,hr,holiday,weekday,workingday,weathersit,temp,atemp,hum,windspeed,casual,registered,cnt'.split(',')
CATEGORIES = {'identification','calendar','weather','count_component','target'}
STATUSES = {'CONFIRMED','EMPIRICALLY_SUPPORTED','UNRESOLVED'}
SEMANTIC_TYPES = {'identifier','date','nominal_category','binary_category','cyclic_category',
                  'ordinal_weather_category','continuous_normalized','discrete_count'}
FIELDS = {'name','label_fr','label_en','description_fr','description_en','category','storage_type',
          'semantic_type','documented_domain','observed_domain','distinct_count','unit','encoding',
          'example','availability_at_prediction','leakage_risk','related_variables','future_processing_notes',
          'interpretation_precautions','documentation_status','sources','evidence','is_target'}
EXPECTED_CATEGORIES = {name:'calendar' for name in NAMES[1:9]}
EXPECTED_CATEGORIES.update({name:'weather' for name in NAMES[9:14]})
EXPECTED_CATEGORIES.update(instant='identification',casual='count_component',registered='count_component',cnt='target')


def strict_json_load(path: Path) -> dict:
    """Refuser les constantes non JSON et les clés ambiguës dupliquées."""
    def invalid(value: str) -> None:
        raise ValueError(f'Constante JSON interdite : {value}')
    def unique(pairs: list[tuple[str, Any]]) -> dict:
        result={}
        for key,value in pairs:
            if key in result: raise ValueError(f'Clé JSON dupliquée : {key}')
            result[key]=value
        return result
    return json.loads(Path(path).read_text(encoding='utf-8'),parse_constant=invalid,object_pairs_hook=unique)


def plain(value: Any) -> Any:
    """Convertir uniquement les scalaires utilisés pour les métadonnées observées."""
    return value.item() if isinstance(value,np.generic) else value


def observed_domain(values: pd.Series, name: str) -> dict:
    """Mesurer le domaine présent, distinct du domaine théorique documenté."""
    categorical={'season','yr','mnth','hr','holiday','weekday','workingday','weathersit'}
    return {'minimum':plain(values.min()),'maximum':plain(values.max()),
            'values': [plain(v) for v in sorted(values.unique())] if name in categorical else None}


def local_absolute_paths(value: Any) -> list[str]:
    """Repérer les chemins locaux absolus, tout en autorisant les URL des sources."""
    found=[]
    if isinstance(value,dict):
        for key,item in value.items(): found.extend(local_absolute_paths(key)); found.extend(local_absolute_paths(item))
    elif isinstance(value,list):
        for item in value: found.extend(local_absolute_paths(item))
    elif isinstance(value,str):
        if value.startswith(('https://','http://')): return []
        if (PureWindowsPath(value).drive or value.startswith(('/','\\','file://'))
                or re.search(r'(?i)(?:\b[A-Z]:[\\/]|\\\\[^\\ ]+\\|/Users/|/home/)',value)):
            found.append(value)
    return found


def validate_dictionary(dictionary: dict, hourly: pd.DataFrame) -> list[str]:
    """Renvoyer toutes les non-conformités ; une ambiguïté documentée est autorisée."""
    errors=[]
    if not isinstance(dictionary,dict): return ['Racine JSON attendue : objet']
    variables=dictionary.get('variables')
    if not isinstance(variables,list): return ['Liste variables absente']
    names=[v.get('name') if isinstance(v,dict) else None for v in variables]
    if len(names)!=17: errors.append('17 variables requises')
    if len(set(str(n) for n in names))!=len(names): errors.append('Noms dupliqués')
    if names!=NAMES: errors.append('Noms ou ordre différents de la référence')
    if list(hourly.columns)!=NAMES or names!=list(hourly.columns): errors.append('En-tête horaire différent')
    if local_absolute_paths(dictionary): errors.append('Chemin absolu local interdit')
    registry=dictionary.get('sources',{})
    for variable in variables:
        if not isinstance(variable,dict): errors.append('Fiche variable invalide'); continue
        name=variable.get('name','?')
        missing=FIELDS-set(variable)
        if missing: errors.append(f'{name}: champs absents {sorted(missing)}'); continue
        if name not in NAMES or name not in hourly: continue
        if variable['category'] not in CATEGORIES or variable['category']!=EXPECTED_CATEGORIES[name]:
            errors.append(f'{name}: catégorie invalide')
        if variable['semantic_type'] not in SEMANTIC_TYPES: errors.append(f'{name}: type sémantique invalide')
        expected_semantic = ('identifier' if name=='instant' else 'date' if name=='dteday'
            else 'continuous_normalized' if name in ['temp','atemp','hum','windspeed']
            else 'discrete_count' if name in ['casual','registered','cnt']
            else 'cyclic_category' if name in ['mnth','hr','weekday']
            else 'binary_category' if name in ['yr','holiday','workingday']
            else 'ordinal_weather_category' if name=='weathersit' else 'nominal_category')
        if variable['semantic_type']!=expected_semantic: errors.append(f'{name}: type sémantique incompatible avec le rôle')
        if variable['documentation_status'] not in STATUSES: errors.append(f'{name}: statut documentaire invalide')
        if variable['documentation_status']=='UNRESOLVED' and not variable['interpretation_precautions']:
            errors.append(f'{name}: ambiguïté sans précaution')
        if variable['storage_type']!=str(hourly[name].dtype): errors.append(f'{name}: type de stockage divergent')
        if variable['observed_domain']!=observed_domain(hourly[name],name): errors.append(f'{name}: domaine observé divergent')
        if variable['distinct_count']!=int(hourly[name].nunique()): errors.append(f'{name}: cardinalité divergente')
        example=variable['example']
        if not isinstance(example,dict) or not {'instant','value'}.issubset(example):
            errors.append(f'{name}: exemple mal formé')
        else:
            row=hourly.loc[hourly.instant.eq(example['instant'])]
            if len(row)!=1 or plain(row.iloc[0][name])!=example['value']: errors.append(f'{name}: exemple invalide')
        if variable['is_target'] is not (name=='cnt'): errors.append(f'{name}: identification cible incorrecte')
        leakage=variable['leakage_risk']
        if not isinstance(leakage,dict) or 'level' not in leakage or not leakage.get('reason'):
            errors.append(f'{name}: risque de fuite non documenté')
        elif (name in ['casual','registered'])!=(leakage['level']=='DIRECT_TARGET_COMPONENT'):
            errors.append(f'{name}: risque direct de fuite incorrect')
        if not variable['sources'] or any(s not in registry for s in variable['sources']): errors.append(f'{name}: source non référencée')
        if not isinstance(variable['unit'],dict) or not {'original','dataset'}.issubset(variable['unit']): errors.append(f'{name}: unités mal formées')
        if not isinstance(variable['related_variables'],list) or any(c not in NAMES for c in variable['related_variables']):
            errors.append(f'{name}: relations invalides')
        for field in ['label_fr','label_en','description_fr','description_en','availability_at_prediction',
                      'documented_domain','future_processing_notes','interpretation_precautions']:
            if not variable[field]: errors.append(f'{name}: champ vide {field}')
        if not variable['evidence']: errors.append(f'{name}: distinction des preuves absente')
        elif (not isinstance(variable['evidence'],list) or any(
                not isinstance(item,dict) or item.get('kind') not in
                {'DOCUMENTED','OBSERVED','DEDUCED','HYPOTHESIS','PROJECT_CONVENTION'}
                or not item.get('text') for item in variable['evidence'])):
            errors.append(f'{name}: nature des preuves invalide')
        if name in ['season','yr','mnth','hr','holiday','weekday','workingday','weathersit']:
            encoding=variable['encoding']
            expected_codes = {'season':range(1,5),'yr':range(2),'mnth':range(1,13),'hr':range(24),
                              'holiday':range(2),'weekday':range(7),'workingday':range(2),'weathersit':range(1,5)}[name]
            if not isinstance(encoding,dict) or set(encoding)!={str(code) for code in expected_codes}:
                errors.append(f'{name}: domaine des codes invalide')
    return errors


def main() -> int:
    """Valider les fichiers réels, sans dépendre du répertoire courant."""
    try:
        dictionary=strict_json_load(PROJECT_ROOT/'docs/data_dictionary.json')
        hourly=pd.read_csv(PROJECT_ROOT/'data/raw/hour.csv')
        errors=validate_dictionary(dictionary,hourly)
        if errors:
            print('\n'.join(errors),file=sys.stderr); return 1
        print('PASS : 17 variables uniques et ordonnees ; champs, types, domaines, exemples reels, cible, fuites et portabilite conformes.')
        return 0
    except (OSError,ValueError,KeyError,TypeError) as error:
        print(f'Validation impossible : {error}',file=sys.stderr); return 1


if __name__=='__main__':
    raise SystemExit(main())
