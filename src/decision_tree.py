from functions import *



class Node:
    def __init__(self, feature=None, threshold=None, left=None, right=None, prediction=None):
        self.feature = feature
        self.threshold = threshold
        self.left = left
        self.right = right
        self.prediction = prediction

def split_quantitative(X: pd.DataFrame, y, threshold, feature):
    mask_left = X[feature] <= threshold
    mask_right = X[feature] > threshold

    left_X  = X[mask_left]
    left_y  = y[mask_left]
    right_X = X[mask_right]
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

    if isinstance(threshold, (int, float)):
        left_X, left_y, right_X, right_y = split_quantitative(X, y, threshold, feature)
    else:
        left_X, left_y, right_X, right_y = split_qualitative(X, y, threshold, feature)

    node.left = buildtree(left_X, left_y, depth+1)
    node.right = buildtree(right_X, right_y, depth+1)

    return node




