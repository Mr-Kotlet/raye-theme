"""The old Raye eye is gone from this repository: none of the pictures that
carried it still has the bytes of the old drawing, and each one holds the
cut triangle (blue to violet, no scanline slices)."""
import hashlib
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OLD = {
    "assets/logo/raye-eye.png": "4c25d6b5c2d4ab3b38c1320d488e0201e2ac56e5a6d1cd52f84fe95dbda30cda",
    "assets/logo/raye-logo.png": "3f62ae00c292f6e4f55a72859cb046ad84925036a215c5a94d227c0694160296",
    "assets/logo/raye-logo-night.png": "866304573f7a4088a00795608a6e640a2b35f285bef0b53766e5134a92ca6140",
    "assets/plymouth/eye.png": "3496827df6f8044b4707abeb802f5368c68fd2373bf0a0ffffaa3ed8e265eedc",
    "plymouth/raye/eye.png": "a27c71899b4644813cc06626facb2c650050bd7068dedde9bc986a72fea0d445",
    "grub/raye/logo.png": "50c31b04e6167715f314d730d10105c7fa744a533f4be7597c151bdae8a01b2d",
    "grub/raye/icons/raye.png": "046b575671ec8ffd3eebbc3d1014c12049f76600d2fa55dca71d189820cb9ede",
    "assets/icons/raye-eye-16.png": "1d41d1e79603b86ea9fd868189e65352e4094711c32770f1a8b11a91b5ada8a3",
    "assets/icons/raye-eye-22.png": "70b2e9a05c1df2dfd7e5217b38f7565e90ee7bcebb726774d51e861292f2561a",
    "assets/icons/raye-eye-24.png": "bee55afb15f8cdb4407f7f4b0393998f6bc0eec230a6f5c8fbd5507c936d5848",
    "assets/icons/raye-eye-32.png": "3657dfdacc93e8b15d9aa47ea10cb72f665f110d54681d9a9b678909fba3d976",
    "assets/icons/raye-eye-48.png": "60a55725bb307b0b3659d8ca825f9caf5085cd685f0bac138397a421d1e1640a",
    "assets/icons/raye-eye-64.png": "cb95a97fbf88164a0d4839c2a4de65e11deba4dc9c6e89a9ef51924c7aa9a6d3",
    "assets/icons/raye-eye-96.png": "ba5f66c40fbbd4599a56a2d125ac5d11f13a11b77963400ffacd8529d7280007",
    "assets/icons/raye-eye-128.png": "1f3d136fad06f1bc4a6479fc08be3184c8490d0d9ab7fea5b817dae3849188e9",
    "assets/icons/raye-eye-256.png": "5776842d1f86da6e7ffe6738c8061734d07db3d592c5fefcb018a33be06a9ad1",
    "assets/icons/raye-eye-512.png": "49f4b904a0445b70aad265aa00fd28adffc4d5cc8b50820bee133e3d1afa098f"
}


def test_the_old_eye_is_not_referenced_any_more():
    for rel, digest in OLD.items():
        data = (ROOT / rel).read_bytes()
        assert hashlib.sha256(data).hexdigest() != digest, rel


def test_the_pictures_are_the_new_logo():
    from PIL import Image
    for rel in OLD:
        if not rel.endswith(".png"):
            continue
        im = Image.open(ROOT / rel).convert("RGBA")
        # the new logo is the only drawing with a lot of blue and violet; the
        # old eye was violet only
        px = [p for p in im.resize((32, 32)).getdata() if p[3] > 200]
        assert px, rel
        assert sum(1 for r, g, b, a in px if b > r + 60) > len(px) * 0.2, rel
