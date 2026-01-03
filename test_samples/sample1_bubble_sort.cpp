// Sample C++ Program 1: Bubble Sort Implementation
#include <iostream>
#include <vector>

using namespace std;

class BubbleSort {
private:
    vector<int> arr;
    int size;

public:
    BubbleSort(vector<int>& input) {
        arr = input;
        size = input.size();
    }

    void sort() {
        for (int i = 0; i < size - 1; i++) {
            for (int j = 0; j < size - i - 1; j++) {
                if (arr[j] > arr[j + 1]) {
                    // Swap elements
                    int temp = arr[j];
                    arr[j] = arr[j + 1];
                    arr[j + 1] = temp;
                }
            }
        }
    }

    void display() {
        cout << "Sorted array: ";
        for (int i = 0; i < size; i++) {
            cout << arr[i] << " ";
        }
        cout << endl;
    }

    int getElement(int index) {
        if (index >= 0 && index < size) {
            return arr[index];
        }
        return -1;
    }
};

int main() {
    vector<int> data = {64, 34, 25, 12, 22, 11, 90};
    
    BubbleSort sorter(data);
    
    cout << "Original array: ";
    for (int i = 0; i < data.size(); i++) {
        cout << data[i] << " ";
    }
    cout << endl;
    
    sorter.sort();
    sorter.display();
    
    return 0;
}
