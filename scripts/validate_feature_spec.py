"""Valider uniquement une spécification : aucun preprocessing ni moteur de prédiction."""
from __future__ import annotations

import csv
from pathlib import Path
import sys
from typing import Any

PROJECT_ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT_ROOT))
from scripts.validate_data_dictionary import NAMES,local_absolute_paths,strict_json_load

BASELINE_FEATURES=['season','hr','workingday','weathersit','temp','hum','windspeed']
CANDIDATE_FEATURES=['mnth','holiday','weekday','atemp']
EXCLUDED_FEATURES=['instant','yr','casual','registered']
CONTEXT_COLUMNS=['dteday']
GROUPS={'baseline_features':BASELINE_FEATURES,'candidate_features':CANDIDATE_FEATURES,
        'excluded_features':EXCLUDED_FEATURES,'context_columns':CONTEXT_COLUMNS}
REQUIRED={'schema_version','dataset','target',*GROUPS,'feature_definitions','leakage_rules',
          'split_policy','baseline_strategy','optimized_strategy','input_contract','output_contract',
          'unresolved_conventions','limitations','decision_status'}
LEAKAGE_RULES={
    'forbidden_target_components':['casual','registered'],
    'fit_learnable_transformations_on':'train_only',
    'statistical_feature_selection_fit_on':'train_only',
    'outlier_rule_fit_on':'train_only',
    'future_observations_for_past_prediction':False,
    'same_day_realized_aggregates_as_features':False,
    'test_used_for_model_or_feature_choices':False,
    'conditional_weather_evaluation_must_be_labeled':True,
    'same_preprocessing_for_training_and_inference':True}
FORBIDDEN_KEYS={'mean','means','std','stds','scale','scales','scaler_mean','scaler_scale',
    'mean_','scale_','var_','imputation_values','imputer_statistics','statistics_',
    'learned_parameters','fitted_parameters','fitted_categories','categories_',
    'coefficients','weights','coef_','intercept_','split_indices','train_indices',
    'validation_indices','test_indices','correlation_scores','performance_metrics',
    'preprocessing_parameters','preprocessing_state','training_statistics','trained_parameters',
    'imputer','scaler','encoder_state','fitted','fitted_state','feature_correlations','metrics'}


def forbidden_parameter_paths(value: Any,prefix: str='') -> list[str]:
    """Repérer les paramètres appris ou résultats effectifs interdits à cette étape."""
    found=[]
    if isinstance(value,dict):
        for key,item in value.items():
            path=f'{prefix}.{key}' if prefix else key
            if key.lower() in FORBIDDEN_KEYS: found.append(path)
            found.extend(forbidden_parameter_paths(item,path))
    elif isinstance(value,list):
        for index,item in enumerate(value): found.extend(forbidden_parameter_paths(item,f'{prefix}[{index}]'))
    return found


def allowed_domain(name: str,definition: dict) -> dict:
    """Décrire un domaine statique de source ; ne rien estimer sur des données."""
    if name in ['temp','atemp','hum','windspeed']:
        return {'kind':'real','minimum':0,'maximum':1,'finite_only':True}
    if name in ['season','yr','mnth','hr','holiday','weekday','workingday','weathersit']:
        return {'kind':'integer_category','values':sorted(int(code) for code in definition['encoding'])}
    if name in ['casual','registered','cnt']:
        return {'kind':'nonnegative_integer','minimum':0}
    if name=='dteday': return {'kind':'date_string','format':'YYYY-MM-DD','timezone':None}
    return {'kind':'integer_identifier'}


def validate_feature_spec(spec: dict,dictionary: dict,header: list[str]) -> list[str]:
    """Vérifier groupes, domaines, protocoles et contrats sans sélectionner ni entraîner."""
    if not isinstance(spec,dict): return ['Spécification attendue : objet JSON']
    errors=[]
    missing=REQUIRED-set(spec)
    if missing: return [f'Champs obligatoires absents : {sorted(missing)}']
    if spec['schema_version']!='1.0': errors.append('Version de schéma invalide')
    if local_absolute_paths(spec): errors.append('Chemin absolu local interdit')
    if forbidden_parameter_paths(spec): errors.append('Paramètre appris ou résultat prématuré interdit')
    if spec['target']!='cnt': errors.append('La cible unique doit être cnt')
    dataset=spec['dataset']
    if (not isinstance(dataset,dict) or dataset.get('uci_id')!=275
            or dataset.get('primary_path')!='data/raw/hour.csv'
            or dataset.get('dictionary_path')!='docs/data_dictionary.json'
            or dataset.get('reference_only_path')!='data/raw/day.csv'):
        errors.append('Dataset ou chemins sources incohérents')
    if header!=NAMES: errors.append('En-tête réel différent des 17 colonnes originales')
    combined=[]
    for group,expected in GROUPS.items():
        values=spec[group]
        if not isinstance(values,list) or any(not isinstance(v,str) for v in values):
            errors.append(f'{group}: liste de noms requise');continue
        combined.extend(values)
        if len(values)!=len(set(values)): errors.append(f'{group}: feature dupliquée')
        if values!=expected: errors.append(f'{group}: groupe ou ordre invalide')
    if len(combined)!=len(set(combined)): errors.append('Recouvrement entre groupes')
    if set(combined)|{'cnt'}!=set(NAMES) or 'cnt' in combined:
        errors.append('Union des groupes et cible différente des 17 colonnes')
    if set(combined)-set(NAMES): errors.append('Feature inconnue')
    if 'cnt' in spec['baseline_features'] or 'cnt' in spec['candidate_features']:
        errors.append('Cible interdite dans les features')
    for name in ['instant','yr','casual','registered','dteday']:
        if name in spec['baseline_features'] or name in spec['candidate_features']:
            errors.append(f'{name}: entrée numérique interdite')
    reference={v['name']:v for v in dictionary.get('variables',[])}
    definitions=spec['feature_definitions']
    if not isinstance(definitions,dict) or set(definitions)!=set(NAMES):
        errors.append('Définitions complètes des 17 variables requises')
    else:
        for name in NAMES:
            if name not in reference: errors.append(f'{name}: absent du dictionnaire');continue
            definition=definitions[name]; source=reference[name]
            if not isinstance(definition,dict): errors.append(f'{name}: définition invalide');continue
            for field in ['storage_type','semantic_type','documented_domain','observed_domain','unit','documentation_status']:
                if definition.get(field)!=source[field]: errors.append(f'{name}: {field} incompatible avec le dictionnaire')
            if definition.get('allowed_domain')!=allowed_domain(name,source): errors.append(f'{name}: domaine autorisé incompatible')
            expected_group='target' if name=='cnt' else next(g for g,names in GROUPS.items() if name in names)
            if definition.get('group')!=expected_group: errors.append(f'{name}: rôle incohérent')
            for field in ['rationale','availability','constraints','future_treatment','limitations']:
                if not definition.get(field): errors.append(f'{name}: justification ou contrainte absente ({field})')
    leakage=spec['leakage_rules']
    if not isinstance(leakage,dict) or any(leakage.get(k)!=v for k,v in LEAKAGE_RULES.items()):
        errors.append('Règles anti-fuite incohérentes')
    split=spec['split_policy']
    if not isinstance(split,dict): errors.append('Politique temporelle invalide')
    else:
        exact={'method':'chronological','time_columns':['dteday','hr'],'group_by':'dteday',
            'shuffle':False,'split_performed':False,'boundaries_status':'NOT_COMPUTED',
            'fix_before_target_eda':True,'target_eda_scope':'train_only',
            'structural_checks_scope':'full_dataset_allowed','validation_role':'model_and_feature_choices',
            'test_role':'final_evaluation_only'}
        if any(split.get(k)!=v for k,v in exact.items()): errors.append('Politique temporelle ou protection du test invalide')
        if split.get('approximate_fractions')!={'train':.70,'validation':.15,'test':.15}:
            errors.append('Proportions de référence invalides')
        if not split.get('seasonal_limitations'): errors.append('Limites saisonnières non documentées')
    contract=spec['input_contract']
    if not isinstance(contract,dict): errors.append('Contrat entrée invalide')
    else:
        if contract.get('source_order')!=BASELINE_FEATURES: errors.append('Ordre des entrées incohérent')
        fields=contract.get('fields')
        if not isinstance(fields,list) or [f.get('name') for f in fields if isinstance(f,dict)]!=BASELINE_FEATURES:
            errors.append('Contrat entrée incomplet ou mal ordonné')
        else:
            for field in fields:
                name=field['name'];source=reference.get(name,{})
                if (field.get('domain')!=allowed_domain(name,source) or field.get('unit')!=source.get('unit')
                        or field.get('semantic_type')!=source.get('semantic_type')
                        or field.get('observed_domain')!=source.get('observed_domain')
                        or field.get('documentation_status')!=source.get('documentation_status')):
                    errors.append(f'{name}: contrat entrée incompatible')
                if field.get('type')!=('number' if name in ['temp','hum','windspeed'] else 'integer'):
                    errors.append(f'{name}: type entrée incompatible')
                if field.get('required') is not True or field.get('nullable') is not False or field.get('accept_boolean') is not False:
                    errors.append(f'{name}: règles de présence ou type incomplètes')
        policies={'missing_input':'reject','unknown_category':'reject','out_of_domain':'reject',
            'known_but_unseen_in_training':'reject_with_warning_until_policy_validated',
            'valid_but_outside_observed_range':'accept_with_generalization_warning',
            'extra_model_fields':'reject','rare_seen_category':'accept_with_support_warning',
            'physical_temperature_conversion':'not_supported','wind_physical_unit':None,
            'prediction_engine_implemented':False}
        if any(k not in contract or contract[k]!=v for k,v in policies.items()):
            errors.append('Politiques entrée incohérentes ou incomplètes')
        if contract.get('context_columns_separate_from_numeric_input')!=['dteday']:
            errors.append('Date brute autorisée à tort dans les entrées numériques')
    output=spec['output_contract']
    if not isinstance(output,dict): errors.append('Contrat sortie invalide')
    else:
        required_output={'prediction_raw','prediction_nonnegative','display_count','model_version'}
        if not isinstance(output.get('fields'),dict) or set(output['fields'])!=required_output:
            errors.append('Champs de sortie incomplets ou promesses non prévues')
        elif (output['fields']['prediction_raw']!={'type':'number','finite':True,'negative_allowed':True,'unit':'rentals_per_hour'}
              or output['fields']['prediction_nonnegative']!={'type':'number','nullable':True,'minimum':0,'policy_status':'DEFERRED'}
              or output['fields']['display_count']!={'type':'integer','nullable':True,'minimum':0,'policy_status':'DEFERRED'}
              or output['fields']['model_version']!={'type':'string','required':True,'artifact_not_created':True}):
            errors.append('Sémantique des sorties incohérente')
        if output.get('distinguish_raw_and_postprocessed_metrics') is not True or output.get('intervals_or_probabilities_promised') is not False:
            errors.append('Sorties ou métriques non conformes')
    for key,version in [('baseline_strategy','V1'),('optimized_strategy','V2')]:
        strategy=spec[key]
        if not isinstance(strategy,dict) or strategy.get('version')!=version:
            errors.append(f'{key}: stratégie invalide');continue
        if (strategy.get('algorithm')!='multiple_linear_regression_from_scratch_numpy'
                or strategy.get('optimizer')!='gradient_descent' or strategy.get('linear_in_coefficients') is not True
                or strategy.get('implemented') is not False): errors.append(f'{key}: algorithme ou périmètre invalide')
    baseline=spec['baseline_strategy']
    if isinstance(baseline,dict) and baseline.get('source_features')!=BASELINE_FEATURES: errors.append('Features V1 incohérentes')
    if isinstance(baseline,dict) and baseline.get('planned_encoding')!={
        'season':'categorical_reference','hr':'numeric_identity','workingday':'binary_identity',
        'weathersit':'categorical_reference','temp':'source_normalized','hum':'source_normalized','windspeed':'source_normalized'}:
        errors.append('Représentations V1 incohérentes')
    if not spec['limitations'] or not spec['unresolved_conventions']: errors.append('Limites ou ambiguïtés absentes')
    if spec['decision_status']!={'groups':'SPECIFIED_STEP_1_4','statistical_relevance':'NOT_DEMONSTRATED',
        'candidate_choices':'DEFERRED_TO_TRAIN_VALIDATION','encoding_and_postprocessing':'PLANNED_NOT_IMPLEMENTED'}:
        errors.append('Décisions et hypothèses insuffisamment distinguées')
    return errors


def main() -> int:
    """Lire la configuration réelle et l'en-tête, puis retourner un statut technique."""
    try:
        spec=strict_json_load(PROJECT_ROOT/'config/feature_spec.json')
        dictionary=strict_json_load(PROJECT_ROOT/'docs/data_dictionary.json')
        with (PROJECT_ROOT/'data/raw/hour.csv').open(encoding='utf-8',newline='') as source:
            header=next(csv.reader(source))
        errors=validate_feature_spec(spec,dictionary,header)
        if errors:
            print('\n'.join(errors),file=sys.stderr);return 1
        print('PASS : 17 variables partitionnees ; 7 baseline, 4 candidates, 4 exclues, 1 contexte, 1 cible ; contrats, anti-fuite et protocole conformes. Aucun traitement execute.')
        return 0
    except (OSError,ValueError,KeyError,TypeError,StopIteration) as error:
        print(f'Configuration invalide : {error}',file=sys.stderr);return 1


if __name__=='__main__':
    raise SystemExit(main())
