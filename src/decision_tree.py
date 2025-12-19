from functions import *
from typing import Literal, Union, List

class InternalNode:
    def __init__(
            self,
            feature: str,
            threshold: Union[int,float,list[list[str]]],
            left: "InternalNode",
            right: "InternalNode",
    ) -> None:
        self.feature = feature
        self.threshold = threshold
        self.left = left
        self.right = right
    
    def is_categorical(self) -> bool:
        return isinstance(self.threshold, (list))

class LeafNode:
    def __init__(
            self,
            value: Literal[0, 1],
    ) -> None:
        LeafNode.value = value






class Node:
    def __init__(self, feature=None, threshold=None, left=None, right=None, prediction=None, value=None):
        self.feature = feature
        self.threshold = threshold
        self.left = left
        self.right = right
        self.prediction = prediction
        self.value = value

    def is_not_leaf(self):
        return self.value is None

def split_quantitative(X: pd.DataFrame, y, threshold, feature):
    mask_left = X[feature] <= threshold
    mask_right = X[feature] > threshold

    left_X  = X[mask_left]
    right_X = X[mask_right]

    left_y  = y[mask_left]
    right_y = y[mask_right]

    return left_X, left_y, right_X, right_y

def split_qualitative(X: pd.DataFrame, y: pd.Series, split, feature):
    mask_left  = X[feature].isin(split[0])
    mask_right = X[feature].isin(split[1])

    left_X  = X[mask_left]
    left_y  = y[mask_left]
    right_X = X[mask_right]
    right_y = y[mask_right]

    return left_X, left_y, right_X, right_y



    
def buildtree(X : pd.DataFrame, y: pd.Series, depth=0):
    if depth > 3 or len(y.unique()) == 1:
        leaf = Node()
        leaf.value = y.mode()[0]
        return leaf
    
    information_gain, threshold, feature = optimal_threshold(X, y)


    node = Node()
    node.feature = feature
    node.threshold = threshold
    print(feature)
    print(threshold)
    print(information_gain)

    if isinstance(threshold, (int, float)):
        left_X, left_y, right_X, right_y = split_quantitative(X, y, threshold, feature)
    else:
        left_X, left_y, right_X, right_y = split_qualitative(X, y, threshold, feature)

    node.left = buildtree(left_X, left_y, depth+1)
    node.right = buildtree(right_X, right_y, depth+1)

    return node

def walktree(test_X: pd.Series, id_X: pd.Series, tree:Node) -> pd.Series:

    result: list[list[int, int]] = []
    for i in range(len(id_X)):
        branch = tree
        while branch.value == 1 or branch.value == 0:
            print("yes")
            if test_X[branch.feature].isin(branch.threshold[0]):
                branch = tree.right
            else:
                branch = tree.left
        result.append([id_X[i], branch.value])
    return result








