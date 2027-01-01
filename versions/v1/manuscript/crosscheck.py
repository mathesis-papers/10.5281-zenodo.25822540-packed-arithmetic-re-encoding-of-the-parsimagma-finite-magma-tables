from collections import Counter
from itertools import permutations, product
import json
from math import comb
from pathlib import Path

rows = json.loads(Path('countermodels.json').read_text())
results = json.loads(Path('checks.json').read_text())
categories = Counter()
for row, checked in zip(rows, results['models']):
    assert row['id'] == checked['id']
    table = row['table']
    size = len(table)
    packed = int(checked['packed_nat_hex'], 16)
    digits = []
    for position in range(size * size):
        packed, digit = divmod(packed, size)
        digits.append(digit)
    assert packed == 0 and digits == [value for line in table for value in line]
    if size in (2, 3, 5):
        degrees = []
        for labels in permutations(range(size)):
            inverse = [labels.index(value) for value in range(size)]
            transformed = [[labels[table[inverse[left]][inverse[right]]] for right in range(size)]
                           for left in range(size)]
            degree = 0
            for left_order, right_order in product(range(size), repeat=2):
                difference = sum((-1) ** (left_order - left + right_order - right)
                                 * comb(left_order, left) * comb(right_order, right) * transformed[left][right]
                                 for left in range(left_order + 1) for right in range(right_order + 1)) % size
                if difference:
                    degree = max(degree, left_order + right_order)
            degrees.append(degree)
        assert min(degrees) == checked['polynomial']['degree']
        assert degrees[0] == checked['fixed_label_degree']
        category = 'constant_or_affine' if min(degrees) <= 1 else f'degree_{min(degrees)}'
        if size == 5:
            labels = checked['polynomial']['labels']
            assert labels == [0, 1, 3, 4, 2]
            assert all(labels[table[left][right]] == (3 * labels[left] + 3 * labels[right]) % 5
                       for left, right in product(range(5), repeat=2))
            assert degrees[0] == 5
    elif size == 4:
        vector_count = 0
        cyclic_count = 0
        for labels in permutations(range(4)):
            inverse = [labels.index(value) for value in range(4)]
            transformed = [[labels[table[inverse[left]][inverse[right]]] for right in range(4)]
                           for left in range(4)]
            constant = transformed[0][0]
            if (all(transformed[left][right] == transformed[left][0] ^ transformed[0][right] ^ constant
                    for left, right in product(range(4), repeat=2))
                and all(transformed[left ^ right][0] == transformed[left][0] ^ transformed[right][0] ^ constant
                        for left, right in product(range(4), repeat=2))
                and all(transformed[0][left ^ right] == transformed[0][left] ^ transformed[0][right] ^ constant
                        for left, right in product(range(4), repeat=2))):
                vector_count += 1
            cyclic_count += any(all(labels[table[left][right]] == (constant + alpha * labels[left] + beta * labels[right]) % 4
                                    for left, right in product(range(4), repeat=2))
                                for alpha, beta in product(range(4), repeat=2))
        assert vector_count > 0 and cyclic_count == 0
        category = 'binary_vector_affine'
    else:
        partitions = checked['balanced_partition_obstructions']
        assert len(partitions) == 10
        assert len({tuple(item['block_containing_zero']) for item in partitions}) == 10
        for obstruction in partitions:
            block = set(obstruction['block_containing_zero'])
            assert len(block) == 3 and 0 in block
            left = obstruction['fixed_left']
            first = obstruction['first_right']
            second = obstruction['second_right']
            assert (first in block) == (second in block)
            assert obstruction['outputs'] == [table[left][first], table[left][second]]
            assert (table[left][first] in block) != (table[left][second] in block)
        category = 'not_polynomial_mod_6_under_any_relabelling'
    assert category == checked['category']
    categories[category] += 1
assert dict(categories) == results['classification']
print(json.dumps({'crosschecked_countermodels': len(rows), 'classification': dict(sorted(categories.items())),
                  'method': 'forward differences, direct affine identities, repeated divmod, balanced partitions'}, sort_keys=True))
