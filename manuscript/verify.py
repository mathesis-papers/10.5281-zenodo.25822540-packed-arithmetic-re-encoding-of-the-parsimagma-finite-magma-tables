import argparse
from collections import Counter
from itertools import combinations, permutations, product
import json
from pathlib import Path
import re


def relabel(table, labels):
    size = len(table)
    transformed = [[0] * size for _ in range(size)]
    for left, right in product(range(size), repeat=2):
        transformed[labels[left]][labels[right]] = labels[table[left][right]]
    return transformed


def affine_cyclic(table):
    size = len(table)
    constant = table[0][0]
    left_coefficient = (table[1][0] - constant) % size
    right_coefficient = (table[0][1] - constant) % size
    if all(table[left][right] == (left_coefficient * left + right_coefficient * right + constant) % size
           for left, right in product(range(size), repeat=2)):
        return [constant, left_coefficient, right_coefficient]
    return None


def affine_binary_vector(table):
    constant = table[0][0]
    left_columns = [table[1][0] ^ constant, table[2][0] ^ constant]
    right_columns = [table[0][1] ^ constant, table[0][2] ^ constant]
    def apply(columns, value):
        return (columns[0] if value & 1 else 0) ^ (columns[1] if value & 2 else 0)
    if all(table[left][right] == constant ^ apply(left_columns, left) ^ apply(right_columns, right)
           for left, right in product(range(4), repeat=2)):
        return {'constant': constant, 'left_columns': left_columns, 'right_columns': right_columns}
    return None


def invert(matrix, prime):
    size = len(matrix)
    augmented = [[value % prime for value in row] + [int(column == index) for column in range(size)]
                 for index, row in enumerate(matrix)]
    for column in range(size):
        pivot = next(index for index in range(column, size) if augmented[index][column])
        augmented[column], augmented[pivot] = augmented[pivot], augmented[column]
        inverse = pow(augmented[column][column], -1, prime)
        augmented[column] = [(value * inverse) % prime for value in augmented[column]]
        for index in range(size):
            if index != column:
                multiplier = augmented[index][column]
                augmented[index] = [(value - multiplier * pivot_value) % prime
                                    for value, pivot_value in zip(augmented[index], augmented[column])]
    return [row[size:] for row in augmented]


def polynomial_coefficients(table, inverse):
    prime = len(table)
    return [[sum(inverse[left_degree][left] * table[left][right] * inverse[right_degree][right]
                 for left, right in product(range(prime), repeat=2)) % prime
             for right_degree in range(prime)] for left_degree in range(prime)]


def polynomial_value(coefficients, left, right, prime):
    return sum(coefficient * pow(left, left_degree, prime) * pow(right, right_degree, prime)
               for left_degree, row in enumerate(coefficients)
               for right_degree, coefficient in enumerate(row)) % prime


def congruence_conflict(table, divisor):
    seen = {}
    for left, right in product(range(len(table)), repeat=2):
        key = (left % divisor, right % divisor)
        residue = table[left][right] % divisor
        if key in seen and seen[key][2] != residue:
            previous = seen[key]
            return {'divisor': divisor, 'first': list(previous[:2]), 'second': [left, right],
                    'output_residues': [previous[2], residue]}
        seen[key] = (left, right, residue)
    return None


def parse_equation(equation):
    tokens = re.findall(r'[A-Za-z]+|[()*=]', equation)
    assert ''.join(tokens) == re.sub(r'\s+', '', equation)
    position = 0
    def atom():
        nonlocal position
        token = tokens[position]
        position += 1
        if token == '(':
            expression = term()
            assert tokens[position] == ')'
            position += 1
            return expression
        assert token.isalpha()
        return token
    def term():
        nonlocal position
        expression = atom()
        while position < len(tokens) and tokens[position] == '*':
            position += 1
            expression = (expression, atom())
        return expression
    left = term()
    assert tokens[position] == '='
    position += 1
    right = term()
    assert position == len(tokens)
    return left, right


def evaluate(expression, assignment, operation):
    if isinstance(expression, str):
        return assignment[expression]
    return operation(evaluate(expression[0], assignment, operation), evaluate(expression[1], assignment, operation))


def check_identity(equation, size, operation):
    left, right = parse_equation(equation)
    variables = sorted(set(re.findall(r'[A-Za-z]+', equation)))
    witness = None
    checked = 0
    for values in product(range(size), repeat=len(variables)):
        assignment = dict(zip(variables, values))
        checked += 1
        if evaluate(left, assignment, operation) != evaluate(right, assignment, operation) and witness is None:
            witness = assignment
    return witness is None, witness, checked


def verify(rows):
    inverses = {prime: invert([[pow(value, degree, prime) for degree in range(prime)]
                              for value in range(prime)], prime) for prime in (2, 3, 5)}
    results = []
    categories = Counter()
    total_cells = 0
    total_assignments = 0
    for row in rows:
        table = row['table']
        size = len(table)
        assert size in (2, 3, 4, 5, 6)
        assert all(len(line) == size and all(isinstance(value, int) and 0 <= value < size for value in line)
                   for line in table)
        packed = sum(table[left][right] * size ** (left * size + right)
                     for left, right in product(range(size), repeat=2))
        decoded = lambda left, right: (packed // size ** (left * size + right)) % size
        assert 0 <= packed < size ** (size * size)
        assert all(decoded(left, right) == table[left][right] for left, right in product(range(size), repeat=2))
        total_cells += size * size
        truth = []
        for key in ('equation1', 'equation2'):
            direct = check_identity(row[key], size, lambda left, right: table[left][right])
            arithmetic = check_identity(row[key], size, decoded)
            assert direct == arithmetic
            truth.append(direct)
            total_assignments += 2 * direct[2]
        assert truth[0][0] and not truth[1][0]
        result = {'id': row['id'], 'size': size, 'packed_nat_hex': hex(packed), 'packed_bits': packed.bit_length(),
                  'premise_assignments': truth[0][2], 'conclusion_assignments': truth[1][2],
                  'conclusion_counterassignment': truth[1][1]}
        labels_list = list(permutations(range(size)))
        if size in inverses:
            best = None
            for labels in labels_list:
                transformed = relabel(table, labels)
                coefficients = polynomial_coefficients(transformed, inverses[size])
                assert all(polynomial_value(coefficients, left, right, size) == transformed[left][right]
                           for left, right in product(range(size), repeat=2))
                degree = max((left_degree + right_degree for left_degree, line in enumerate(coefficients)
                              for right_degree, coefficient in enumerate(line) if coefficient), default=0)
                if labels == tuple(range(size)):
                    result['fixed_label_degree'] = degree
                if best is None or degree < best['degree']:
                    best = {'degree': degree, 'labels': list(labels), 'coefficients': coefficients}
            result['polynomial'] = best
            category = 'constant_or_affine' if best['degree'] <= 1 else f'degree_{best["degree"]}'
        elif size == 4:
            cyclic = []
            vectors = []
            for labels in labels_list:
                transformed = relabel(table, labels)
                if affine_cyclic(transformed) is not None:
                    cyclic.append(list(labels))
                vector = affine_binary_vector(transformed)
                if vector is not None:
                    vectors.append({'labels': list(labels), **vector})
            assert not cyclic and vectors
            result['binary_vector_affine'] = vectors[0]
            result['cyclic_affine_labels_count'] = len(cyclic)
            category = 'binary_vector_affine'
        else:
            conflicts = []
            for labels in labels_list:
                transformed = relabel(table, labels)
                conflict = congruence_conflict(transformed, 2) or congruence_conflict(transformed, 3)
                assert conflict is not None
                conflicts.append({'labels': list(labels), **conflict})
            result['crt_obstructions'] = conflicts
            partitions = []
            for others in combinations(range(1, 6), 2):
                block = {0, *others}
                witness = next((left, first, second, table[left][first], table[left][second])
                               for left, first, second in product(range(6), repeat=3)
                               if (first in block) == (second in block)
                               and (table[left][first] in block) != (table[left][second] in block))
                partitions.append({'block_containing_zero': sorted(block),
                                   'fixed_left': witness[0], 'first_right': witness[1],
                                   'second_right': witness[2], 'outputs': list(witness[3:])})
            result['balanced_partition_obstructions'] = partitions
            category = 'not_polynomial_mod_6_under_any_relabelling'
        result['category'] = category
        categories[category] += 1
        results.append(result)
    assert len(rows) == 100
    return {'source_revision': '2e53f040e648432f47e29b33f3547395b87bd367',
            'countermodels': len(rows), 'decoded_cells': total_cells,
            'identity_assignments_both_encodings': total_assignments,
            'classification': dict(sorted(categories.items())),
            'max_packed_bits': max(row['packed_bits'] for row in results), 'models': results}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, default=Path('countermodels.json'))
    parser.add_argument('--output', type=Path, default=Path('checks.json'))
    arguments = parser.parse_args()
    result = verify(json.loads(arguments.input.read_text()))
    arguments.output.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'models'}, sort_keys=True))


if __name__ == '__main__':
    main()
