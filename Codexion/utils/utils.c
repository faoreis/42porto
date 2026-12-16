#include "codexion.h"

bool ft_is_valid_number(const char *str)
{
    if (str == NULL || *str == '\0')
        return false;

    while (*str)
    {
        if (*str < '0' || *str > '9')
            return false;
        str++;
    }
    return true;
}

int	ft_strcmp(const char *s1, const char *s2)
{
    int i;

	i = 0;
	while (s1[i] == s2[i] && s1[i] && s2[i])
		i++;
	return ((unsigned char)s1[i] - (unsigned char)s2[i]);
}