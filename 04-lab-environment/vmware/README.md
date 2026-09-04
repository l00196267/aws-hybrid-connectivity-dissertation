# VMware Lab Environment

VMware provides the simulated on-premises component of the hybrid
cloud prototype.

The primary virtual machine is an Ubuntu Customer Gateway running
strongSwan.

## Role in the architecture

The VMware environment represents the on-premises data-centre side of
the AWS Site-to-Site VPN connection.

The Ubuntu Customer Gateway provides:

- IPsec termination;
- network routing;
- packet forwarding;
- strongSwan VPN services;
- diagnostic and performance testing capabilities.

## Related resources

Customer Gateway documentation:

`ubuntu-customer-gateway/`

AWS infrastructure:

`../../05-terraform/`

Experimental evidence:

`../../10-evidence/`
