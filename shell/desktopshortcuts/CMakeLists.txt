# Desktop shortcuts for installed apps: raye-desktop-shortcut adds one
# (Start's "Add to desktop"), removes one, and syncs them when the
# applications folders change (the .path unit starts the .service, which
# and the .service run at sign-in too, through the links below). No compiled code.

install(PROGRAMS raye-desktop-shortcut DESTINATION ${CMAKE_INSTALL_PREFIX}/libexec)
install(FILES raye-desktop-shortcuts.service raye-desktop-shortcuts.path
    DESTINATION ${KDE_INSTALL_SYSTEMDUSERUNITDIR})
install(CODE "
    file(MAKE_DIRECTORY \"\$ENV{DESTDIR}${KDE_INSTALL_SYSTEMDUSERUNITDIR}/default.target.wants\")
    file(CREATE_LINK ../raye-desktop-shortcuts.path
        \"\$ENV{DESTDIR}${KDE_INSTALL_SYSTEMDUSERUNITDIR}/default.target.wants/raye-desktop-shortcuts.path\" SYMBOLIC)
    file(CREATE_LINK ../raye-desktop-shortcuts.service
        \"\$ENV{DESTDIR}${KDE_INSTALL_SYSTEMDUSERUNITDIR}/default.target.wants/raye-desktop-shortcuts.service\" SYMBOLIC)
")

if(BUILD_TESTING)
    add_subdirectory(tests)
endif()
