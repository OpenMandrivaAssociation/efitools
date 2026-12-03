%global debug_package %{nil}

Summary:	Tools for secure booting efi images
Name:		efitools
Version:	1.9.2
Release:	7
Group:		System
License:	GPLv2+
URL:		https://git.kernel.org/pub/scm/linux/kernel/git/jejb/efitools.git
Source0:	https://git.kernel.org/pub/scm/linux/kernel/git/jejb/efitools.git/snapshot/efitools-%{version}.tar.gz
Patch0:		fix-spelling-error.patch
Patch1:		efitools-fix-linking.patch
Patch2:		efitools-1.9.2-openssl4.patch
# _XOPEN_SOURCE=700 hides mktemp().
Patch3:		efitools-1.9.2-mkstemp.patch
ExclusiveArch:	%{efi}
BuildRequires:	make
BuildRequires:	efi-srpm-macros
BuildRequires:	help2man
BuildRequires:	gnu-efi
BuildRequires:	perl-File-Slurp
BuildRequires:	binutils-devel
BuildRequires:	pkgconfig(openssl)
BuildRequires:	openssl
BuildRequires:	sbsigntools
Requires:	coreutils
Requires:	mtools
Requires:	parted
Requires:	util-linux
Recommends:	sbsigntools

%description
Tools for creating and manipulating signed efi binaries
for systems with secure boot bioses

%prep
%autosetup -p1

# (tpg) fix build with LLVM/clang
sed -i -e 's/-fno-toplevel-reorder//g' Make.rules
# gnu-efi 3.0.16+ already emits a PE. -O binary drops the DOS header, so
# sbsign rejects the image. The default target is efi-app-$(ARCH).
sed -i '/ifeq ($(ARCH),aarch64)/,/endif/s/^[[:space:]]*FORMAT = -O binary$//' Make.rules
# --target also forces the input format. binutils 2.47 then rejects the ELF .so.
sed -i 's/--target=efi-app-\$(ARCH)/-O efi-app-$(ARCH)/' Make.rules
# strptime() needs _XOPEN_SOURCE. That macro hides u_char and u_int,
# which the EFI OID table uses, so keep the default BSD typedefs too.
sed -i 's/^CFLAGS[[:space:]]*=/& -D_XOPEN_SOURCE=700 -D_DEFAULT_SOURCE/' Make.rules

%build
%set_build_flags
# /usr/bin/ld is lld, which does not emit an EFI image gnu-efi objcopy can sign.
%make_build -j1 LD=ld.bfd

%install
%make_install DOCDIR=%{buildroot}%{_docdir}/%{name}/ CFLAGS="%{optflags}" LD=ld.bfd

# Remove COPYING and README installed by "make install"
# Those two files are packaged later.
rm -f %{buildroot}/%{_datadir}/%{name}/COPYING
rm -f %{buildroot}/%{_datadir}/%{name}/README

%files
%doc COPYING README
%{_bindir}/*
%dir %{_datadir}/%{name}
%{_datadir}/%{name}/*
%doc %{_mandir}/man1/*
