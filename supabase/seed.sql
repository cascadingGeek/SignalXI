-- Local development only: passwords for the two login roles (spec _root 0005). Never reuse in production.
alter role signalxi_worker with password 'signalxi_worker_local';
alter role signalxi_api with password 'signalxi_api_local';
