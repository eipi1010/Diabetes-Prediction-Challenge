from tree_utils import *
from typing import Literal, Union, List
import pandas as pd
import numpy as np




class InternalNode:
    def __init__(
            self,
            threshold: Union[int,float,list[list[str]]],
            feature: str,
            left: Union["InternalNode", "LeafNode"] = None,
            right: Union["InternalNode", "LeafNode"] = None,
    ) -> None:
        self.threshold = threshold
        self.feature = feature
        self.left = left
        self.right = right
    
    def is_categorical(self) -> bool:
        if isinstance(self.threshold, (list)) and len(self.threshold) == 2:
            return True
        elif isinstance(self.threshold, (int, float, np.integer, np.floating)):
            return False
        else:
            raise ValueError(
                f"is_categorical() received unexpected threshold value: "
                f"{self.threshold} (type: {type(self.threshold)})"
                )


class LeafNode:
    def __init__(
            self,
            value: Literal[0, 1],
    ) -> None:
        self.value = value

class DecisionTree:
    def __init__(
            self,
            X_train: pd.DataFrame,
            y_train: pd.Series,
    ) -> None:
        self.X_train = X_train
        self.y_train = y_train
        self.root = None
   
    def buildtree(self, X_train: pd.DataFrame, y_train: pd.Series, is_RootNode: bool = True) -> Union[LeafNode, InternalNode]:
        if len(X_train) == 0:
            print("X_train was 0")
            return

        info_gain, optimal_threshold, optimal_feature = optimal_split(X_train, y_train)

        if info_gain < 0.1 or len(y_train.unique()) == 1:
            majority = y_train.mode()[0]/len(y_train)
            node = LeafNode(
                value = majority
            )
            if is_RootNode:
                self.root = node
            return node
        
        node = InternalNode(
            threshold = optimal_threshold,
            feature = optimal_feature,
        )

        if is_RootNode:
            self.root = node

        if node.is_categorical():
            train_list = split_qualitative(X_train, y_train, optimal_threshold, optimal_feature)
        else:
            train_list = split_quantitative(X_train, y_train, optimal_threshold, optimal_feature)
        
        X_train_left, y_train_left, X_train_right, y_train_right = train_list

        if len(y_train_left) == 0:
            majority = y_train_right.mode()[0]/len(y_train_right)
            node = LeafNode(
                value = majority
            )
            return node
        
        elif len(y_train_right) == 0:
            majority = y_train_left.mode()[0]/len(y_train_left)
            node = LeafNode(
                value = majority
            )
            return node

        node.left = self.buildtree(X_train_left, y_train_left, False)
        node.right = self.buildtree(X_train_right, y_train_right, False)

        return node
    
    def walktree(self, X_test: pd.DataFrame, id_ref:str) -> List:
        predictions: list[list[int]] = []
        for _, row in X_test.iterrows():
            node: Union["InternalNode", "LeafNode"] = self.root
            while isinstance(node, InternalNode):
                if isinstance(node.threshold, (int,float, np.integer, np.float)):
                    if row[node.feature] <= node.threshold:
                        node = node.left
                    elif row[node.feature] > node.threshold:
                        node = node.right
                elif isinstance(node.threshold, list):
                    if row.loc[node.feature] in node.threshold[0]:
                        node = node.left
                    elif row.loc[node.feature] in node.threshold[1]:
                        node = node.right
                else:
                    raise ValueError(f"node.threshold: {node.threshold} is of unidentifiable type: {type(node.threshold)}")
            predictions.append([row[id_ref], node.value])


        return predictions

    def drawtree(self, node: Union["InternalNode", "LeafNode"] = None) -> None:
        if node is None:
            node = self.root

        if isinstance(node, InternalNode):
            print(node.feature, node.threshold)
            self.drawtree(node.left)
            self.drawtree(node.right)

        elif isinstance(node, LeafNode):
            print(node.value)
            return