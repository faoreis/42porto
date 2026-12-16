#ifndef CODEXION_H
# define CODEXION_H

# include <stdio.h>
# include <stdlib.h>
# include <unistd.h>

bool ft_validate_args(char **argv);
bool ft_is_valid_number(const char *str);
bool ft_is_valid_scheduler(char *str);
int	ft_strcmp(const char *s1, const char *s2);

#endif
