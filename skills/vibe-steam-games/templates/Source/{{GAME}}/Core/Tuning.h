// The numbers people tune, read from Content/Data/tuning.csv (key,value,note). Core/ is plain C++: nothing of Unreal in it,
// so its tests build and run in seconds (Tests/, CMakeLists.txt).
#pragma once

#include <map>
#include <string>

namespace core {

class Tuning {
public:
	/** Reads the CSV's text. False, with why in Error, if a line isn't "key,number[,note]" or a key is there twice. */
	bool Parse(const std::string& Csv);

	/** The number for Key. A key that isn't there gives 0 and is remembered in Error: a test looks. */
	double Get(const std::string& Key);

	std::string Error;

private:
	std::map<std::string, double> Values;
};

}  // namespace core
