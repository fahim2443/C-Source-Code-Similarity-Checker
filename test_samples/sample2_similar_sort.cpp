// Sample C++ Program 2: Similar Bubble Sort (slightly modified)
#include <iostream>
#include <vector>

using namespace std;

class BubbleSorter {
private:
    vector<int> numbers;
    int count;

public:
    BubbleSorter(vector<int>& input) {
        numbers = input;
        count = input.size();
    }

    void performSort() {
        for (int i = 0; i < count - 1; i++) {
            for (int j = 0; j < count - i - 1; j++) {
                if (numbers[j] > numbers[j + 1]) {
                    // Swap elements
                    int temp = numbers[j];
                    numbers[j] = numbers[j + 1];
                    numbers[j + 1] = temp;
                }
            }
        }
    }

    void printResult() {
        cout << "Sorted array: ";
        for (int i = 0; i < count; i++) {
            cout << numbers[i] << " ";
        }
        cout << endl;
    }

    int getValue(int index) {
        if (index >= 0 && index < count) {
            return numbers[index];
        }
        return -1;
    }
};

int main() {
    vector<int> values = {64, 34, 25, 12, 22, 11, 90};
    
    BubbleSorter sorter(values);
    
    cout << "Original array: ";
    for (int i = 0; i < values.size(); i++) {
        cout << values[i] << " ";
    }
    cout << endl;
    
    sorter.performSort();
    sorter.printResult();
    
    return 0;
}
