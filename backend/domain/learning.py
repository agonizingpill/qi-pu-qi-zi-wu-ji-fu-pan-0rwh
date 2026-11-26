from random import Random

from sklearn.linear_model import SGDClassifier
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

LABELS = ('正常', '核对提子', '疑似重复落点')
BASELINE = 'MODEL-1'
BASELINE_WEIGHTS = {'正常': 1.0, '核对提子': 1.0, '疑似重复落点': 1.0}


def _corpus():
    rng = Random(441)
    signals = []
    labels = []
    for case in range(90):
        category = case % 3
        signals.append([rng.uniform(2, 12) + category * 4, rng.randint(0, 1) + category * 2,
                        int(category == 2)])
        labels.append(LABELS[category])
    return signals, labels


def _split():
    signals, labels = _corpus()
    return train_test_split(signals, labels, test_size=.3, random_state=44, stratify=labels)


def _train(weights, train, ytrain):
    pipeline = make_pipeline(StandardScaler(),
                             SGDClassifier(loss='hinge', alpha=.01, random_state=44,
                                           class_weight=weights))
    pipeline.fit(train, ytrain)
    return pipeline


def _report(pipeline, hold, yhold):
    predicted = pipeline.predict(hold)
    correct = {label: int(sum(guess == truth for guess, truth in zip(predicted, yhold) if truth == label))
               for label in LABELS}
    return {'per_class': correct, 'accuracy': round(float(pipeline.score(hold, yhold)), 4),
            'n_holdout': len(hold)}


def report(weights):
    train, hold, ytrain, yhold = _split()
    return _report(_train(weights, train, ytrain), hold, yhold)


def calculate(data):
    source = data['source']
    model = data.get('model') or {'code': BASELINE, 'weights': BASELINE_WEIGHTS}
    train, hold, ytrain, yhold = _split()
    pipeline = _train(model['weights'], train, ytrain)
    query = [[source['gap'], source['capture_claim'], int(source['repeat_move'])]]
    return {'label': str(pipeline.predict(query)[0]), 'held_accuracy': round(float(pipeline.score(hold, yhold)), 4),
            'margin': [round(float(x), 4) for x in pipeline.decision_function(query)[0]],
            'n_holdout': len(hold), 'model': model['code']}


def compare(data):
    candidate = data['candidate']
    baseline = data['baseline']
    train, hold, ytrain, yhold = _split()
    candidate_report = _report(_train(candidate['weights'], train, ytrain), hold, yhold)
    baseline_report = _report(_train(baseline['weights'], train, ytrain), hold, yhold)
    regressed = [label for label in LABELS
                 if candidate_report['per_class'][label] < baseline_report['per_class'][label]]
    return {'candidate': {'code': candidate['code'], 'weights': candidate['weights'], **candidate_report},
            'baseline': {'code': baseline['code'], 'weights': baseline['weights'], **baseline_report},
            'regressed': regressed, 'passed': not regressed}


def evaluate(data):
    return compare(data) if data.get('kind') == 'compare' else calculate(data)
