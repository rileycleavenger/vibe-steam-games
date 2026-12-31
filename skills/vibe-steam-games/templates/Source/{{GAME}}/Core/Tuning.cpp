#include "Core/Tuning.h"

#include <cstdlib>
#include <sstream>

namespace core {

bool Tuning::Parse(const std::string& Csv) {
	Values.clear();
	Error.clear();
	std::istringstream In(Csv);
	std::string Line;
	for (int Number = 1; std::getline(In, Line); ++Number) {
		if (!Line.empty() && Line.back() == '\r') Line.pop_back();
		if (Line.empty() || (Number == 1 && Line.rfind("key,", 0) == 0)) continue;
		const size_t Comma = Line.find(',');
		const std::string Key = Line.substr(0, Comma);
		const std::string Text = Comma == std::string::npos ? "" : Line.substr(Comma + 1, Line.find(',', Comma + 1) - Comma - 1);
		char* End = nullptr;
		const double Value = std::strtod(Text.c_str(), &End);
		if (Key.empty() || Text.empty() || *End != '\0' || !Values.emplace(Key, Value).second) {
			Error = "tuning.csv line " + std::to_string(Number) + ": " + Line;
			return false;
		}
	}
	return true;
}

double Tuning::Get(const std::string& Key) {
	const auto Found = Values.find(Key);
	if (Found != Values.end()) return Found->second;
	Error = "no tuning key " + Key;
	return 0.0;
}

}  // namespace core
