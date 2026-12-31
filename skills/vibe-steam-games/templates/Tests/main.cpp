#include <cstring>
#include <fstream>
#include <sstream>

#include "Core/Tuning.h"
#include "TestFramework.h"

TEST_CASE("tuning: reads numbers, refuses a bad line and a key twice") {
	core::Tuning T;
	CHECK(T.Parse("key,value,note\nspeed,2.5,fast\r\nlives,3\n"));
	CHECK_NEAR(T.Get("speed"), 2.5, 1e-9);
	CHECK_NEAR(T.Get("lives"), 3, 1e-9);
	CHECK(T.Error.empty());
	T.Get("nothing");
	CHECK(!T.Error.empty());
	CHECK(!T.Parse("speed,fast\n"));
	CHECK(!T.Parse("speed,1\nspeed,2\n"));
}

TEST_CASE("tuning: the game's own table reads") {
	std::ifstream File(DATA_DIR "/tuning.csv");
	std::stringstream Text;
	Text << File.rdbuf();
	core::Tuning T;
	CHECK(File.good() || File.eof());
	CHECK(T.Parse(Text.str()));
	CHECK(T.Get("max_players") >= 1);
	CHECK(T.Error.empty());
}

// core_tests [part of a name]
int main(int Count, char** Args) {
	int Ran = 0;
	for (const test::Case& C : test::Cases()) {
		if (Count > 1 && !std::strstr(C.Name, Args[1])) continue;
		const int Before = test::Failures();
		C.Run();
		std::printf("%s %s\n", test::Failures() == Before ? "ok  " : "FAIL", C.Name);
		++Ran;
	}
	std::printf("%d tests, %d failed checks\n", Ran, test::Failures());
	return test::Failures() || !Ran ? 1 : 0;
}
