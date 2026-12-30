// A small test harness for Core/, with nothing to install.
#pragma once

#include <cmath>
#include <cstdio>
#include <functional>
#include <string>
#include <utility>
#include <vector>

namespace test {

struct Case {
	const char* Name;
	std::function<void()> Run;
};
inline std::vector<Case>& Cases() {
	static std::vector<Case> All;
	return All;
}
inline int& Failures() {
	static int Count = 0;
	return Count;
}
struct Add {
	Add(const char* Name, std::function<void()> Run) { Cases().push_back({Name, std::move(Run)}); }
};
inline void Fail(const char* File, int Line, const std::string& Text) {
	++Failures();
	std::printf("  FAIL %s:%d: %s\n", File, Line, Text.c_str());
}

}  // namespace test

#define TEST_JOIN2(A, B) A##B
#define TEST_JOIN(A, B) TEST_JOIN2(A, B)
#define TEST_CASE(Name)                                                                     \
	static void TEST_JOIN(TestBody, __LINE__)();                                            \
	static test::Add TEST_JOIN(TestAdd, __LINE__)(Name, TEST_JOIN(TestBody, __LINE__));     \
	static void TEST_JOIN(TestBody, __LINE__)()

#define CHECK(Condition)                                                       \
	do {                                                                       \
		if (!(Condition)) test::Fail(__FILE__, __LINE__, "CHECK(" #Condition ")"); \
	} while (0)

#define CHECK_NEAR(A, B, Tolerance)                                                                          \
	do {                                                                                                     \
		const double TestA = static_cast<double>(A), TestB = static_cast<double>(B);                         \
		if (!(std::fabs(TestA - TestB) <= (Tolerance)))                                                      \
			test::Fail(__FILE__, __LINE__, #A " is " + std::to_string(TestA) + ", not " + std::to_string(TestB)); \
	} while (0)
