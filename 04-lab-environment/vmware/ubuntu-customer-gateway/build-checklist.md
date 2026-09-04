# Ubuntu Customer Gateway Build Checklist

## Virtual machine

- [ ] Ubuntu installed
- [ ] Management interface configured
- [ ] WAN/network-facing interface configured
- [ ] Correct default route confirmed
- [ ] System clock synchronised

## Networking

- [ ] IPv4 forwarding enabled
- [ ] Routing validated
- [ ] MTU validated
- [ ] AWS private subnet route reachable when VPN is active

## strongSwan

- [ ] strongSwan installed
- [ ] AWS Tunnel 1 configured
- [ ] AWS Tunnel 2 configured
- [ ] IPsec state validated
- [ ] XFRM policies validated

## Security

- [ ] No PSKs committed to Git
- [ ] SSH private keys stored outside repository
- [ ] Only required traffic permitted

## Validation

- [ ] Tunnel 1 connectivity tested
- [ ] Tunnel 2 connectivity tested
- [ ] Failover tested
- [ ] Recovery tested
- [ ] Evidence retained
