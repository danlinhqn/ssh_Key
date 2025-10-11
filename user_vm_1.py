#!/usr/bin/env python

'''
Script Create User for SnS
Author: TrungN

'''

import logging
import os, sys
import crypt
import random
import string

logging.basicConfig(level=logging.INFO)
PASSWORD_DEFAULT = "nUz76Xuf6yCXuYa"

class User():
    def __init__(self, user, password=PASSWORD_DEFAULT, pubkey=None, permission=None):
        self.user       = user
        self.password   = password
        self.pubkey     = pubkey
        self.permission = permission
        self.logger     = logging.getLogger('User')

    def __generate_pass(self, size = 15, chars=string.ascii_uppercase + string.ascii_lowercase + string.digits):
        return ''.join(random.choice(chars) for x in range(size)).lower()


    def create_user(self):
        encPass         = crypt.crypt(self.__generate_pass(),"22")
        try:
            status=os.system("useradd -p %s -s /bin/bash -d /home/%s -m %s" % (encPass, self.user, self.user))
            self.logger.info("Create user %s successful." % (self.user))
        except:
            self.logger.error("Create user %s failed with error %s." % (self.user, sys.exc_info()[1]))

    def add_pubkey(self):
        try:
            if self.pubkey:
                #Create .ssh directory
                home_path = "/home/%s/.ssh" % (self.user)
                if not os.path.exists(home_path):
                    os.mkdir(home_path)
                os.chmod(home_path, 0o700)
                #Add pubkey
                file_keys = "/home/%s/.ssh/authorized_keys" % (self.user)
                with open(file_keys, 'w') as f:
                    f.write(self.pubkey)
                os.chmod(file_keys, 0o600)
                os.system('chown -R %s.%s %s' % (self.user, self.user, home_path ))
            else:
                self.logger.error("User dont have pubkey to add")
        except:
            self.logger.error("Have some invalid with %s." % (sys.exc_info()[1]))

    def grant_sudoer(self, noPassword=False):
        if self.permission != 'root':
            return False
        try:
            if noPassword:
                os.system('echo "%s ALL=(ALL) NOPASSWD: ALL" >> /etc/sudoers' % (self.user))
            else:
                os.system('echo "%s ALL=(ALL) ALL" >> /etc/sudoers' % (self.user))
            self.logger.info('Grant sudoer permission for %s successful' % (self.user))
            return True
        except:
            self.logger.error('Grant sudoers permission for %s failed with'.format(self.user, sys.exc_info()[1]))

        return False

info_user = {
    'danlinhqn2': 'ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAACAQDEj/zpL9cew6gPI8CvqBaGjr26GxivsyiFBMfPyVr9CthaVJXlFznbhly08zlbrQaxUizYHcFUx6PKcQyZNPnHRp0T6sQUjSBFCuJsSxdxLqhgyE9zNClpsLq1Q0lregOpO9z7Nf3VcJ2425l5E2qhCRyB2UMEA56ZXvdedp9hrNt4fhUmkUdDTJ9yr0n4+thbM+815/3rgkN2TxDBn5icRcWyjOLOxrqwEaDhG88ft66ZSgH0DAOpawNlLCy/ok9XPkX8Z/UOuTqdjztiLnDhn/zTx4vfP/CWZTEHyQ7tiyv3tvIiHz/QRXRqZ+c394S1fUDp5ZHKQfdPCkYPy3mtiQ7KQQHTO4haWWgpXnuKjS6QBRCMyiDYUwfd0K5/DqQHbkDNRQFRF1JTPRT+x6iVz1Acxn6b2u/jQDiu8ekaOtifAzheEKB/kq9M3vjajw9m0jHTHfCvGgXi9o4Q6uBJ4JEdSI1Lcypdyw8SKcSNsplcyVyPx/PMyRT5nYg+eH8np18y2hAn480XspBru69OjA8g5+aANSkKseQjnmxOIXNg8JgONucthf1NW36uPKmpAmdeti0I4oqr766NymOMy1qXk8cbT/K6dwh2nE8c1a+nLKyAKMJ7FMzH730G+PwuMwBd2KpXJNW8vAthlCxW7PdWLG68iUPJxvc/T8dhAQ== danlinhqn3@example.com',
}

logger = logging.getLogger(__name__)
if os.getegid() != 0:
    sys.exit("Only root can run this script.")

for k, v in info_user.items():
    logger.info('Create user %s with password default' % (k))
    user = User(k,pubkey=v, permission='root')
    user.create_user()
    user.add_pubkey()
    user.grant_sudoer(noPassword=True)
    print("---------------------------------------")

#