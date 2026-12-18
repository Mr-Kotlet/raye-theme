find_package(Python3 REQUIRED COMPONENTS Interpreter)
add_test(NAME desktopshortcuts COMMAND ${Python3_EXECUTABLE} -B ${CMAKE_CURRENT_SOURCE_DIR}/test_shortcuts.py)
