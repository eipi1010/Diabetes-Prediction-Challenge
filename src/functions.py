import numpy as np # linear algebra
import pandas as pd # data processing, CSV file I/O (e.g. pd.read_csv)
import math


def load_data():
    sample = pd.read_csv("../data/sample_submission.csv")
    train = pd.read_csv("../data/train.csv")
    test = pd.read_csv("../data/test.csv")

    return sample, train, test


def possible_splits(n, l=None, res=None):
    if l is None:
        l = []
    if res is None:
        res = []

    if len(l) == n:
        res.append(l.copy())
        return res

    possible_splits(n, l + [0], res)
    possible_splits(n, l + [1], res)
    return res


def split(X, y, threshold):
    left_X, left_y = [] , []
    right_X, right_y = [] , []

    for i in range(len(X)):
        if X[i] > threshold:
            right_X.append(X[i])
            right_y.append(y[i])
        else:
            left_X.append(X[i])
            right_y.append(y[i])

    return left_X, left_y, right_X, right_y

# Calculates the optimal split for a maximal information gain in a feature that is qualitative
def qualitative_max_info_gain(X: pd.Series([str]), y: pd.Series([int])) -> int:
    left_max: list = []
    right_max: list = []
    information_max: float = 0
    unique_values: np.array([str]) = X.unique()
    unique_split : list[list[int]] = possible_splits(len(unique_values))
    for i in range(len(unique_split)):
        left: list[str] = []
        right: list[str] = []
        for j in range(len(unique_split[i])):
            if unique_split[i][j]:
                right.append(unique_values[j])
            else:
                left.append(unique_values[j])
            right_y: pd.Series([int]) = y[X.isin(right)]
            left_y: pd.Series([int]) = y[X.isin(left)]
            ig:float = information_gain(y, left_y, right_y)
            
            if information_max < ig:
                information_max = ig
                split_max = [left, right]
                
    return information_max, split_max,

# Calculates the optimal split for a maximal information gain in a feature that is quantitative
def quantitative_max_info_gain(X: pd.Series([int]), y: pd.Series([int])) -> int:
    thresholds: np.array([int]) = X.unique()
    threshold_max = thresholds[0]
    information_max: float = 0
    for threshold in thresholds:
        left_y = y[X <= threshold]
        right_y = y[X > threshold]
        ig: float = information_gain(y, left_y, right_y)

        if information_max < ig:
            information_max = ig
            threshold_max = threshold

    return information_max, threshold_max


def information_gain(parent_y: pd.Series([int]), left_y: pd.Series([int]), right_y: pd.Series([int])) -> float:
    
    parent_length: int = len(parent_y)
    parent_positive: int = parent_y.sum()
    parent_negative: int = parent_length - parent_positive

    left_length: int = len(left_y)
    left_positive: int = left_y.sum()
    left_negative: int = left_length - left_positive

    right_length: int = len(right_y)
    right_positive: int = right_y.sum()
    right_negative: int = right_length - right_positive

    if left_positive == 0 or left_negative == 0 or right_positive == 0 or right_negative == 0:
        return 0

    left_entropy: float = (left_positive/left_length) * math.log(1/(left_positive/left_length),2) + (left_negative/left_length) * math.log(1/(left_negative/left_length), 2)
    right_entropy: float = (right_positive/right_length) * math.log(1/(right_positive/right_length), 2) + (right_negative/right_length) * math.log(1/(right_negative/right_length), 2)
    parent_entropy: float = (parent_positive/parent_length) * math.log(1/(parent_positive/parent_length), 2) + (parent_negative/parent_length) * math.log(1/(parent_negative/parent_length), 2)
            
    information_gain: float = parent_entropy - (left_length/parent_length)*left_entropy - (right_length/parent_length)*right_entropy

    return information_gain


def optimal_threshold_one(data:pd.DataFrame()) -> [float, float, str]:

    cat_cols:list = []
    con_cols:list = []
    y = data['diagnosed_diabetes']

    for i in range(1, len(data.axes[1])-1):
        if (data[data.axes[1][i]]).dtype == object:
            cat_cols.append(data.axes[1][i])
        else:
            con_cols.append(data.axes[1][i])

    information_max = 0
    threshold_max = 0
    feature_max = cat_cols[0]

    for feature in con_cols:
        feature_data = data[feature]
        information_gain, threshold = quantitative_max_info_gain(feature_data, y)
        
        if information_gain > information_max:
            threshold_max = threshold
            information_max = information_gain
            feature_max = feature
        '''

        
        print( 
            f"Feature name: {feature:<40} "
            f"Testing Threshold: {threshold:<20} "
            f"Information Gain: {information_gain}")
        '''

    for feature in cat_cols:
        feature_data = data[feature]
        information_gain, threshold = qualitative_max_info_gain(feature_data, y)
        
        if information_gain > information_max:
            threshold_max = threshold
            information_max = information_gain
            feature_max = feature
        '''

        
        print( 
            f"\nFeature name: {feature:<40} \n"
            f"Information Gain: {information_gain}"
            f"Testing Threshold: {threshold} ")
        '''


        
    return information_max, threshold_max, feature_max


        