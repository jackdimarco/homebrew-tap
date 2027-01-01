class Harpoon < Formula
  desc "Native diagnostics for Docker, Compose and Kubernetes"
  homepage "https://harpoon.jdimarco.com/"

  if OS.mac?
    url "https://github.com/jackdimarco/harpoon/releases/download/v0.2.0/harpoon-v0.2.0-macos-arm64.tar.gz"
    sha256 "ad0dee5ef04d871b695505d7a0f82d3fca87bcfbfb099f9a5aa3ca4229f4025c"
  else
    url "https://github.com/jackdimarco/harpoon/releases/download/v0.2.0/harpoon-v0.2.0-linux-x86_64.tar.gz"
    sha256 "3d46315383993dda9eddeac2b639ff755adc418dd8f84f8ceb9cdb3cafacfe98"
  end

  license "MIT"

  on_macos do
    depends_on arch: :arm64
  end

  on_linux do
    depends_on arch: :x86_64
  end

  def install
    libexec.install "harpoon", "fonts", "THIRD_PARTY_NOTICES.txt"
    libexec.install "libwgpu_native.so", "third_party" if OS.linux?
    bin.write_exec_script libexec/"harpoon"
  end

  test do
    assert_equal "harpoon #{version}", shell_output("#{bin}/harpoon --version").strip
    assert_path_exists libexec/"fonts/SpaceGrotesk-Regular.ttf"
    assert_path_exists libexec/"fonts/JetBrainsMono-Regular.ttf"
    assert_path_exists libexec/"libwgpu_native.so" if OS.linux?
    assert_match "shop", shell_output("#{bin}/harpoon --demo ps")
  end
end
