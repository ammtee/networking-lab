import ipaddress
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import subnet  # noqa: E402

N = ipaddress.ip_network


def test_describe_slash26():
    d = subnet.describe(N("192.168.10.64/26"))
    assert d["mask"] == "255.255.255.192"
    assert d["broadcast"] == "192.168.10.127"
    assert d["first_host"] == "192.168.10.65"
    assert d["last_host"] == "192.168.10.126"
    assert d["usable_hosts"] == 62


def test_host_address_finds_its_network(capsys):
    assert subnet.main(["192.168.10.77/26"]) == 0
    assert "network: 192.168.10.64" in capsys.readouterr().out


def test_point_to_point_31():
    assert subnet.describe(N("10.0.0.0/31"))["usable_hosts"] == 2


@pytest.mark.parametrize("hosts,prefix", [(2, 30), (10, 28), (50, 26), (62, 26), (63, 25), (254, 24), (255, 23)])
def test_prefix_for_hosts(hosts, prefix):
    assert subnet.prefix_for_hosts(hosts) == prefix


def test_split():
    subs = subnet.split(N("10.0.0.0/16"), 24)
    assert len(subs) == 256 and str(subs[1]) == "10.0.1.0/24"
    with pytest.raises(ValueError):
        subnet.split(N("10.0.0.0/24"), 16)


def test_vlsm_no_overlap_and_fits():
    plan = subnet.vlsm(N("172.16.0.0/22"), [10, 200, 50, 100])
    nets = [n for _, n in plan]
    assert [str(n) for n in nets] == ["172.16.0.0/24", "172.16.1.0/25", "172.16.1.128/26", "172.16.1.192/28"]
    for i, a in enumerate(nets):
        for b in nets[i + 1:]:
            assert not a.overlaps(b)


def test_vlsm_out_of_space():
    with pytest.raises(ValueError):
        subnet.vlsm(N("192.168.1.0/24"), [200, 100])
